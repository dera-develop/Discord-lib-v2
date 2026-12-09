import asyncio
from typing import Callable
from logging import Logger, getLogger
from aiohttp import ClientSession

from .exception_catcher import ExceptionCatcher, StopConnection, ReConnection, ReStartConnection
from .websocket import WebsocketController, RecvData
from discord_lib2.logger import LOGGER_MASTER_NAME

class UserTaskControllerError(Exception):
  def __init__(self, error: str) -> None:
    super().__init__(f"task controller error | {error}")

class FailedWebsocketConnectionError(Exception):
  def __init__(self, message: str) -> None:
    super().__init__(f"failed gateway connection | message: {message}")
    self.message = message

class _Task:
  def __init__(self, func: Callable, reconnect_stop: bool) -> None:
    self.func = func
    self.task: asyncio.Task|None = None
    self.reconnect_stop = reconnect_stop

class UserTaskController:
  def __init__(self, logger: Logger, lock_name_head: str) -> None:
    self.__logger = logger
    self.__lock_name_head = lock_name_head
    self.__tasks: dict[str, _Task] = {}

  async def __task_stop_process(self, task: asyncio.Task|None):
    if task:
      try:
        task.cancel()
        await task
      except asyncio.CancelledError:
        pass
      return True
    return False

  def __lock_check(self, task_name: str):
    if task_name[:len(self.__lock_name_head)] == self.__lock_name_head: raise UserTaskControllerError(f"invalid task-name, strings beginning with {task_name!r} are reserved for internal system use and can't be used")

  def get_all_task_names(self):
    return list(self.__tasks.keys())

  def get_task_reconnect_stop(self, key: str):
    return self.__tasks[key].reconnect_stop

  def add_task(self, task_name: str, task_function: Callable, reconnect_stop: bool=False, lib_system_task: bool=False):
    if not lib_system_task:
      self.__lock_check(task_name)
    if task_name in self.__tasks: raise UserTaskControllerError(f"task {task_name!r} duplicated")
    self.__tasks[task_name] = _Task(task_function, reconnect_stop)

  def start_task(self, task_name: str):
    if task_name not in self.__tasks: raise UserTaskControllerError(f"unknown task {task_name!r}")
    if self.__tasks[task_name].task is not None: self.__logger.warning(f"task {task_name!r} already started")
    self.__tasks[task_name].task = asyncio.create_task(self.__tasks[task_name].func())
    self.__logger.info(f"task started (ws task-manager) | {task_name!r}")

  async def stop_task(self, task_name: str):
    if task_name not in self.__tasks: raise UserTaskControllerError(f"unknown task {task_name!r}")
    if await self.__task_stop_process(self.__tasks[task_name].task):  self.__logger.info(f"task stopped (ws task-manager) | {task_name!r}")
    else: self.__logger.warning(f"task {task_name!r} not started")

  async def del_task(self, task_name: str, lib_system_task: bool=False):
    if not lib_system_task:
      self.__lock_check(task_name)
    if task_name not in self.__tasks: raise UserTaskControllerError(f"unknown task {task_name!r}")
    await self.stop_task(task_name)
    self.__tasks.pop(task_name)
    self.__logger.info(f"task deleted (ws task-manager) | {task_name!r}")


class WebsocketSingleConnection:
  def __init__(self, logger_name: str, first_connection_target: str, op_to_tasks: dict[int, Callable], compress: bool, send_rate: int=120) -> None:
    self.logger = getLogger(f"{LOGGER_MASTER_NAME}.ws-connection.{logger_name}")
    self.__first_connection_target = first_connection_target
    self.__target_url = first_connection_target
    self.__op_to_tasks = op_to_tasks

    self.__SYSTEM_TASK_HEAD = "__DLv2_WS-TASK"
    self.__SYSTEM_TASK_TRIGGER = f"{self.__SYSTEM_TASK_HEAD}_op-dispatcher"
    self.__event_user_task_con = UserTaskController(self.logger, self.__SYSTEM_TASK_HEAD)
    self.__event_user_task_con.add_task(self.__SYSTEM_TASK_TRIGGER, self.__worker_event_trigger, False, True)

    self.__exception_catcher = ExceptionCatcher(self.logger)
    self.__ws_connection = WebsocketController(self.logger, self.__exception_catcher, compress, send_rate)

  async def __worker_event_trigger(self):
    self.logger.info(f"dispatcher started")
    try:
      while True:
        event_data: RecvData = await self.__ws_connection.get_recv()
        self.logger.debug(f"RECV | op: {event_data.op}, t: {event_data.t}, s: {event_data.s}")
        if event_data.op not in self.__op_to_tasks:
          self.logger.error(f"unknown op | op: {event_data.op}")
        else:
          try:
            await self.__op_to_tasks[event_data.op](self.__event_user_task_con, event_data.d, event_data.t)
          except Exception as e:
            self.logger.exception(f"event task execution error | reason: {str(e)!r}")
    except asyncio.CancelledError:
      await self.__exception_catcher.set_v(ExceptionCatcher.STOP, 1000, "trigger stopped")
    except Exception as e:
      self.logger.exception(f"worker error | reason: {str(e)!r}")
      await self.__exception_catcher.set_v(ExceptionCatcher.STOP, 1000, "event trigger error")

  async def __start_trigger_task(self):
    self.__event_user_task_con.start_task(self.__SYSTEM_TASK_TRIGGER)

  async def __stop_trigger_task(self):
    await self.__event_user_task_con.del_task(self.__SYSTEM_TASK_TRIGGER, True)

  async def __delete_user_task(self, only_reconnect_stop: bool=False):
    for k in self.__event_user_task_con.get_all_task_names():
      if k[:len(self.__SYSTEM_TASK_HEAD)] == self.__SYSTEM_TASK_HEAD: continue
      if only_reconnect_stop and not self.__event_user_task_con.get_task_reconnect_stop(k): continue
      await self.__event_user_task_con.del_task(k)

  async def __run_session(self, url: str):
    await self.__exception_catcher.reset_queue()
    res = await self.__ws_connection.connect(self.__connection_session, url, self.__proxy)
    if not res:
      raise FailedWebsocketConnectionError("failed connection")
    try:
      await self.__exception_catcher.get_v()
    except StopConnection as e:
      await self.__delete_user_task()
      await self.__stop_trigger_task()
      await self.__ws_connection.disconnect(e.close_code, e.close_reason)
      self.logger.info("disconnected, ws session closed")
      raise
    except ReConnection as e:
      await self.__delete_user_task(True)
      await self.__ws_connection.disconnect(e.close_code, e.close_reason)
      self.logger.info("disconnected -> reconnect")
      raise
    except ReStartConnection as e:
      await self.__delete_user_task()
      await self.__ws_connection.disconnect(e.close_code, e.close_reason)
      self.logger.info("disconnected -> restart connection")
      raise
    except asyncio.CancelledError:
      await self.__delete_user_task()
      await self.__stop_trigger_task()
      await self.__ws_connection.disconnect()
      raise
    except Exception as e:
      self.logger.exception(f"application error | reason: {str(e)}")
      await self.__delete_user_task()
      await self.__stop_trigger_task()
      await self.__ws_connection.disconnect()
      raise StopConnection()

  async def __connection_loop(self):
    self.logger.info(f"start connection loop")
    wait_time = 1
    wait_count = 0
    await self.__start_trigger_task()
    while True:
      try:
        await self.__run_session(self.__target_url)
      except StopConnection:
        return
      except ReConnection:
        wait_time = 1
        wait_count = 0
        continue
      except ReStartConnection:
        self.__target_url = self.__first_connection_target
        wait_time = 1
        wait_count = 0
      except FailedWebsocketConnectionError:
        if wait_count >= 10:
          self.logger.error(f"gateway connection failed count: 10, connection  process closed")
          return
        wait_count += 1
        self.logger.error(f"failed connection websocket | target: {self.__target_url}")
        self.logger.info(f"waiting reconnect interval... ({wait_time}s)")
        await asyncio.sleep(wait_time)
        wait_time *= 2
      except asyncio.CancelledError:
        return

  async def send_data(self, data: dict):
    await self.__ws_connection.send(data)

  def get_sequence(self):
    return self.__ws_connection.last_sequence

  async def set_exception(self, name: str, code: int, log_message: str):
    await self.__exception_catcher.set_v(name, code, log_message)

  async def get_closed(self):
    if self.__ws_connection.ws_connection is None: return True
    return self.__ws_connection.ws_connection.closed

  def set_next_session_url(self, url: str):
    self.__target_url = url

  async def start_session_loop(self, session: ClientSession, proxy: str|None):
    self.__connection_session = session
    self.__proxy = proxy
    task = asyncio.create_task(self.__connection_loop())
    return task