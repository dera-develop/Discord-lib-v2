from typing import Any
import asyncio

from .connection import WebsocketSingleConnection, UserTaskController
from .exception_catcher import ExceptionCatcher
from discord_lib2.cache.system.system import SystemCacheVault

class DispatchEventData:
  def __init__(self, name: str, data: Any) -> None:
    self.name = name
    self.data = data

class EventGateway(WebsocketSingleConnection):
  GATEWAY_QUERY = "?v=10&encoding=json&compress=zlib-stream"
  OP_DISPATCH = 0
  OP_HEARTBEAT = 1
  OP_IDENTIFY = 2
  OP_PRESENCE_UPDATE = 3
  OP_VOICE_STATE_UPDATE = 4
  OP_RESUME = 6
  OP_RECONNECT = 7
  OP_REQUEST_GUILD_MEMBERS = 8
  OP_INVALID_SESSION = 9
  OP_HELLO = 10
  OP_HEARTBEAT_ACK = 11
  OP_REQUEST_SOUNDBOARD_SOUNDS = 31
  OP_REQUEST_CHANNEL_INFO = 43
  TASK_HEARTBEAT = "heartbeat"
  def __init__(self, log_name: str, first_connection_target: str, system_cache: SystemCacheVault) -> None:
    op_to_tasks = {
      self.OP_DISPATCH: self.__event_dispatch,
      self.OP_HEARTBEAT: self.__event_heartbeat,
      self.OP_RECONNECT: self.__event_reconnect,
      self.OP_INVALID_SESSION: self.__event_invalid_session,
      self.OP_HELLO: self.__event_hello,
      self.OP_HEARTBEAT_ACK: self.__event_heartbeat_ack
    }
    self.system_cache = system_cache
    self.dispatch_queue = asyncio.Queue()
    self.heartbeat_interval = 0
    self.heartbeat_sended = 0
    self.heartbeat_received = 0
    self.identify_flag = True
    super().__init__(log_name, "/".join([first_connection_target, self.GATEWAY_QUERY]), op_to_tasks, True)

  def set_next_session_url(self, url: str):
    return super().set_next_session_url("/".join([url, self.GATEWAY_QUERY]))

  def get_data_heartbeat(self):
    return {
      "op": self.OP_HEARTBEAT,
      "d": super().get_sequence()
    }

  def get_data_identify(self):
    data = {
      "op": self.OP_IDENTIFY,
      "d": {
        "token": self.system_cache.bot_token,
        "intents": self.system_cache.bot_intents,
        "properties": {
          "os": self.system_cache.os_type,
          "browser": "discord_lib2",
          "device": "discord_lib2"
        }
      }
    }
    return data

  def get_data_reconnect(self):
    return {
      "op": self.OP_RESUME,
      "d": {
        "token": self.system_cache.bot_token,
        "session_id": self.system_cache.resume.session_id,
        "seq": super().get_sequence()
      }
    }

  async def get_dispatch_data(self):
    return await self.dispatch_queue.get()

  async def reconnect(self, log_msg: str, code: int=4000):
    await super().set_exception(ExceptionCatcher.RECONNECT, code, log_msg)

  async def __event_dispatch(self, task_con: UserTaskController, d: Any, t: str):
    await self.dispatch_queue.put(DispatchEventData(t, d))

  async def __event_heartbeat(self, task_con: UserTaskController, d: Any, t: str):
    await super().send_data(self.get_data_heartbeat())

  async def __event_reconnect(self, task_con: UserTaskController, d: Any, t: str):
    await super().set_exception(ExceptionCatcher.RECONNECT, 4000, "received reconnect event")

  async def __event_invalid_session(self, task_con: UserTaskController, d: Any, t: str):
    if d: await super().set_exception(ExceptionCatcher.RECONNECT, 4000, "received invalid session (d: true)")
    else:
      self.identify_flag = True
      await super().set_exception(ExceptionCatcher.RESTART, 1000, "received invalid session")

  async def __event_hello(self, task_con: UserTaskController, d: Any, t: str):
    heartbeat_interval: int = d.get("heartbeat_interval")
    if heartbeat_interval is None: await super().set_exception(ExceptionCatcher.STOP, 1000, "invalid received data format | heartbeat_interval don't exist")
    self.heartbeat_interval = heartbeat_interval
    task_con.add_task(self.TASK_HEARTBEAT, self.__worker_heartbeat, True, True)
    task_con.start_task(self.TASK_HEARTBEAT)
    if self.identify_flag:
      await super().send_data(self.get_data_identify())
      self.identify_flag = False
    else:
      await super().send_data(self.get_data_reconnect())

  async def __event_heartbeat_ack(self, task_con: UserTaskController, d: Any, t: str):
    self.heartbeat_received += 1

  async def __worker_heartbeat(self):
    self.logger.info(f"task started | heartbeat worker, time: {self.heartbeat_interval}ms")
    self.heartbeat_sended = 0
    self.heartbeat_received = 0
    interval: float = self.heartbeat_interval/1000
    try:
      while True:
        await asyncio.sleep(interval/2)
        if self.heartbeat_received != self.heartbeat_sended:
          self.logger.warning(f"heartbeat ACK delayed ({interval/2} second(s) after sending)")
        await asyncio.sleep(interval/2)
        if self.heartbeat_received == self.heartbeat_sended:
          await super().send_data(self.get_data_heartbeat())
          self.heartbeat_sended += 1
        else:
          self.logger.error(f"heartbeat error | send: {self.heartbeat_sended}, recv: {self.heartbeat_received}")
          await super().set_exception(ExceptionCatcher.RECONNECT, 4000, "heartbeat error")
    except asyncio.CancelledError:
      return
    except Exception as e:
      self.logger.exception(f"Application error | reason: {str(e)}")
      await super().set_exception(ExceptionCatcher.STOP, 1000, "heartbeat worker error")