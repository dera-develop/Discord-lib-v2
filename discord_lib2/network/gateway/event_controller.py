import asyncio
from typing import Any

from discord_lib2.logger import Logger
from discord_lib2.runtime.exception_catcher import ExceptionCatcher2
from discord_lib2.cache.system.system import SystemCacheVault
from .websocket import WebsocketController, RecvData

class DispatchEventData:
  def __init__(self, name: str, data: Any) -> None:
    self.name = name
    self.data = data

class EventGatewayController:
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
  OP_ALL = [
    OP_DISPATCH,
    OP_HEARTBEAT,
    OP_IDENTIFY,
    OP_PRESENCE_UPDATE,
    OP_VOICE_STATE_UPDATE,
    OP_RESUME,
    OP_RECONNECT,
    OP_REQUEST_GUILD_MEMBERS,
    OP_INVALID_SESSION,
    OP_HELLO,
    OP_HEARTBEAT_ACK,
    OP_REQUEST_SOUNDBOARD_SOUNDS,
    OP_REQUEST_CHANNEL_INFO
  ]

  def __init__(self, logger: Logger, exception_catcher: ExceptionCatcher2, system_cache: SystemCacheVault) -> None:
    self.logger = logger.get_child("gateway_event_controller")
    self.ws_controller = WebsocketController(logger, "event", exception_catcher, self.get_data_heartbeat, system_cache.proxy, True)
    self.exception_catcher = exception_catcher
    self.system_cache = system_cache
    self.dispatch_queue = asyncio.Queue()
    self.event_functions = {
      #self.OP_HEARTBEAT: self.__event_send_heartbeat,
      self.OP_DISPATCH: self.__event_dispatch,
      self.OP_RECONNECT: self.__event_reconnect,
      self.OP_INVALID_SESSION: self.__event_invalid_session,
      self.OP_HELLO: self.__event_hello
    }

  def get_data_heartbeat(self):
    return {
      "op": self.OP_HEARTBEAT,
      "d": self.ws_controller.last_sequence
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

  def ge_datat_reconnect(self):
    return {
      "op": self.OP_RESUME,
      "d": {
        "token": self.system_cache.bot_token,
        "session_id": self.system_cache.resume.session_id,
        "seq": self.ws_controller.last_sequence
      }
    }

  async def connect(self) -> bool:
    connect_url = "/".join([self.system_cache.gateway.gateway_url, self.GATEWAY_QUERY])
    result = await self.ws_controller.connect(connect_url)
    if result:
      self.ws_controller.add_additional_task(asyncio.create_task(self.__worker_event_trigger()), "event trigger")
    return result

  async def disconnect(self, code: int=1000, reason: str="system shutdown"):
    await self.ws_controller.disconnect(code, reason)

  async def session_close(self):
    await self.ws_controller.close_session()

  async def send(self, data: dict):
    await self.ws_controller.send(data)

  async def get_dispatch(self) -> DispatchEventData:
    return await self.dispatch_queue.get()

  async def __worker_event_trigger(self):
    self.logger.info(f"task started | event trigger")
    try:
      while True:
        event_data = await self.ws_controller.get_recv()
        self.logger.debug(f"received event | op: {event_data.op}, t: {event_data.t}, s: {event_data.s}")
        if event_data.op in self.event_functions:
          await self.event_functions[event_data.op](event_data.d, event_data.t)
        elif event_data.op not in self.OP_ALL:
          self.logger.error(f"unknown op code | op: {event_data.op}")
    except asyncio.CancelledError:
      return
    except Exception as e:
      self.logger.exception(f"Application error | reason: {str(e)}")
      await self.exception_catcher.set_v(ExceptionCatcher2.STOP, 1000, "event trigger error")

  async def __event_send_heartbeat(self, d: Any, t: str):
    await self.ws_controller.send(self.get_data_heartbeat())

  async def __event_dispatch(self, d: Any, t: str):
    await self.dispatch_queue.put(DispatchEventData(t, d))

  async def __event_reconnect(self, d: Any, t: str):
    await self.exception_catcher.set_v(ExceptionCatcher2.RECONNECT, 4000, "received reconnect event")

  async def __event_invalid_session(self, d: Any, t: str):
    if d:
      await self.exception_catcher.set_v(ExceptionCatcher2.RECONNECT, 4000, "received invalid session (op: 9, d: true)")
    else:
      await self.exception_catcher.set_v(ExceptionCatcher2.RESTART, 1000, "received invalid session (op: 9, d: false)")

  async def __event_hello(self, d: Any, t: str):
    interval: int = d.get("heartbeat_interval")
    if interval is None: await self.exception_catcher.set_v(ExceptionCatcher2.STOP, 1000, "invalid received data format | heartbeat_interval don't exist")
    await self.ws_controller.start_heartbeat(interval, self.OP_HEARTBEAT_ACK, self.OP_HEARTBEAT)
    if self.system_cache.resume.reconnect_gateway_url == "":
      await self.ws_controller.send(self.get_data_identify())
    else:
      await self.ws_controller.send(self.ge_datat_reconnect())