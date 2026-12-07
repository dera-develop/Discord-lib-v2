import asyncio
import aiohttp
import json
import zlib
from typing import Any, Callable

from discord_lib2.logger import Logger
from discord_lib2.runtime.exception_catcher import ExceptionCatcher2

class WebsocketConnectionError(Exception):
  def __init__(self, error: str) -> None:
    super().__init__(f"connection error | {error}")

class WebsocketTaskError(Exception):
  def __init__(self, error: str) -> None:
    super().__init__(f"task error | {error}")

class RecvData:
  MISSING = object()
  def __init__(self, data: dict[str, Any]) -> None:
    self.op = data.get("op", self.MISSING)
    self.d  = data.get("d",  self.MISSING)
    self.s  = data.get("s",  self.MISSING)
    self.t  = data.get("t",  self.MISSING)

class _Decompressor:
  ZLIB_SUFFIX = b"\x00\x00\xff\xff"
  def __init__(self, output_queue: asyncio.Queue) -> None:
    self.buffer = bytearray()
    self.decompressor = zlib.decompressobj()
    self.decoder = json.JSONDecoder()
    self.queue = output_queue

  async def decode(self, msg: str):
    pos = 0
    length = len(msg)
    while pos < length:
      json_data, index = self.decoder.raw_decode(msg[pos:])
      await self.queue.put(json_data)
      pos += index

  async def decompress(self, recv_msg: aiohttp.WSMessage) -> bool:
    if recv_msg.type != aiohttp.WSMsgType.BINARY:  return True
    json_raw: str|None = None
    if isinstance(recv_msg.data, bytes):
      self.buffer.extend(recv_msg.data)
      if len(self.buffer) >= 4 and self.buffer[-4:] == self.ZLIB_SUFFIX:
        json_raw = self.decompressor.decompress(self.buffer).decode("utf-8")
        self.buffer.clear()
        await self.decode(json_raw)
    return False

class WebsocketController:
  def __init__(self, logger: Logger, log_name: str, exception_catcher: ExceptionCatcher2, heartbeat_func: Callable[[], dict[str, Any]], proxy: str|None=None, compress: bool=False, send_rate: int=120) -> None:
    self.logger = logger.get_child(f"websocket.{log_name}")
    self.log_name = log_name
    self.exception_catcher = exception_catcher
    self.get_heartbeat_data = heartbeat_func
    self.proxy = proxy
    self.compress = compress
    self.send_rate = send_rate

    self.session: aiohttp.ClientSession|None = None
    self.ws_connection: aiohttp.ClientWebSocketResponse|None = None

    self.send_queue = asyncio.Queue()
    self.recv_queue = asyncio.Queue()

    self.__task_rate_controller: asyncio.Task|None = None
    self.__task_recv: asyncio.Task|None = None
    self.__task_send: asyncio.Task|None = None
    self.__task_heartbeat: asyncio.Task|None = None

    self.additional_tasks: dict[str, asyncio.Task] = {}

    self.send_bucket = 0
    self.heartbeat_interval = 0
    self.heartbeat_ack_op: int = 0
    self.heartbeat_restart_op: int|None=None
    self.heartbeat_received = 0
    self.heartbeat_sended = 0

    self.last_sequence: int|None = None

  async def connect(self, url: str, timeout: int=10) -> bool:
    self.logger.info(f"try connection | target: {url}")
    if self.session is None: self.session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=timeout))
    if self.ws_connection is not None:
      self.logger.error(f"already connected | try reconnection")
      await self.exception_catcher.set_v(ExceptionCatcher2.RECONNECT, 4000, "try reconnect")
      while True: await asyncio.sleep(1)
    try:
      if self.proxy is None:
        self.ws_connection = await self.session.ws_connect(url)
      else:
        self.ws_connection = await self.session.ws_connect(url, proxy=self.proxy)
      await self.run_base_task()
      self.logger.info("websocket connection succesfull")
    except asyncio.TimeoutError:
      self.logger.error(f"connection timeout")
      return False
    except aiohttp.ClientConnectorDNSError as e:
      self.logger.error(f"DNS error | reason: {str(e)}")
      return False
    except Exception as e:
      self.logger.exception(f"connection error (exception) | reason: {str(e)}")
      return False
    return True

  async def disconnect(self, close_code: int=1000, close_reason: str="system shutdown") -> bool:
    await self.stop_all_task()
    if self.ws_connection is None:
      self.logger.error("connection process was not performed")
      return False
    await self.ws_connection.close(code=close_code, message=close_reason.encode("utf-8"))
    self.ws_connection = None
    return True

  async def close_session(self) -> None:
    if self.session is None: return
    await self.session.close()

  async def get_recv(self) -> RecvData:
    data: dict = await self.recv_queue.get()
    #self.logger.debug(data)
    data_obj = RecvData(data)
    if data_obj.op == self.heartbeat_ack_op:
      self.heartbeat_received += 1
    elif self.heartbeat_restart_op is not None and data_obj.op == self.heartbeat_restart_op:
      await self.__stop_heartbeat()
      await self.start_heartbeat(self.heartbeat_interval, self.heartbeat_ack_op, self.heartbeat_restart_op)
    if not ((self.last_sequence is not None) and (data_obj.s is None)):
      self.last_sequence = data_obj.s
    self.recv_queue.task_done()
    return data_obj

  async def send(self, data: dict):
    await self.send_queue.put(json.dumps(data))

  async def run_base_task(self):
    if self.__task_rate_controller is not None: raise WebsocketTaskError("task rate controller is already running")
    if self.__task_recv is not None:            raise WebsocketTaskError("task receive worker is already running")
    if self.__task_send is not None:            raise WebsocketTaskError("task send worker is already running")
    self.__task_rate_controller = asyncio.create_task(self.__worker_sendrate_controller())
    self.__task_recv = asyncio.create_task(self.__worker_recv())
    self.__task_send = asyncio.create_task(self.__worker_send())

  def add_additional_task(self, task: asyncio.Task, name: str):
    self.additional_tasks[name] = task

  async def stop_single_task(self, task: asyncio.Task|None, name: str):
    if task:
      try:
        task.cancel()
        await task
      except asyncio.CancelledError:
        pass
      finally:
        self.logger.info(f"task stopped | {name}")

  async def stop_all_task(self):
    for k, v in self.additional_tasks.items(): await self.stop_single_task(v, k)
    self.additional_tasks = {}
    await self.stop_single_task(self.__task_rate_controller, "rate controller")
    await self.stop_single_task(self.__task_recv, "recv worker")
    await self.stop_single_task(self.__task_send, "send worker")
    self.__task_rate_controller = None
    self.__task_recv = None
    self.__task_send = None
    await self.__stop_heartbeat()

##### SEND #####
  async def __worker_send(self) -> None:
    if self.ws_connection is None: raise WebsocketConnectionError("connection process was not performed")
    self.logger.info(f"task started | send worker")
    try:
      while True:
        if self.send_bucket > 0:
          self.send_bucket -= 1
          data = await self.send_queue.get()
          await self.ws_connection.send_str(data)
          self.send_queue.task_done()
        else:
          await asyncio.sleep(0.1)
    except asyncio.CancelledError:
      return
    except aiohttp.ClientConnectionResetError:
      await self.exception_catcher.set_v(ExceptionCatcher2.RECONNECT, 4000, "send worker error (ClientConnectionResetError)")
    except Exception as e:
      self.logger.exception(f"Application error | reason: {str(e)}")
      await self.exception_catcher.set_v(ExceptionCatcher2.STOP, 1000, "send worker error")

  async def __worker_sendrate_controller(self):
    self.logger.info(f"task started | rate controller")
    self.send_bucket = 0
    try:
      while True:
        await asyncio.sleep(0.5)
        if self.send_bucket < self.send_rate:
          self.send_bucket += 1
    except asyncio.CancelledError:
      return
    except Exception as e:
      self.logger.exception(f"Application error | reason: {str(e)}")
      await self.exception_catcher.set_v(ExceptionCatcher2.STOP, 1000, "sendrate controller error")
##### SEND #####

##### RECEIVE #####
  async def __worker_recv(self) -> None:
    if self.ws_connection is None: raise WebsocketConnectionError("connection process was not performed")
    self.logger.info(f"task started | recv worker")
    decompressor = _Decompressor(self.recv_queue)
    try:
      while True:
        recv_raw = await self.ws_connection.receive()
        if self.compress:
          st = await decompressor.decompress(recv_raw)
          if st:
            self.logger.warning(f"received non-binary data | type: {recv_raw.type}, code: {self.ws_connection.close_code}, data: {recv_raw.data}")
            await self.exception_catcher.set_v(ExceptionCatcher2.RECONNECT, 4000, "received non-binary data")
            while True:
              await asyncio.sleep(1)
        else:
          await self.recv_queue.put(recv_raw.json())
    except asyncio.CancelledError:
      return
    except Exception as e:
      self.logger.exception(f"Application error | reason: {str(e)}")
      await self.exception_catcher.set_v(ExceptionCatcher2.STOP, 1000, "recieve worker error")
##### RECEIVE #####

##### HEARTBEAT #####
  async def start_heartbeat(self, interval_ms: int, ack_op: int, restart_op: int|None=None) -> None:
    self.heartbeat_interval = interval_ms
    self.heartbeat_ack_op = ack_op
    self.heartbeat_restart_op = restart_op
    self.__task_heartbeat = asyncio.create_task(self.__worker_heartbeat())

  async def __stop_heartbeat(self):
    await self.stop_single_task(self.__task_heartbeat, "heartbeat worker")
    self.__task_heartbeat = None

  async def __worker_heartbeat(self):
    self.logger.info(f"task started | heartbeat worker, time: {self.heartbeat_interval}ms")
    interval: float = self.heartbeat_interval/1000
    self.heartbeat_sended = 0
    self.heartbeat_received = 0
    try:
      while True:
        await asyncio.sleep(interval)
        if self.heartbeat_received == self.heartbeat_sended:
          await self.send(self.get_heartbeat_data())
          self.heartbeat_sended += 1
        else:
          self.logger.error(f"heartbeat error | send: {self.heartbeat_sended}, recv: {self.heartbeat_received}")
          await self.exception_catcher.set_v(self.exception_catcher.RECONNECT, 4000, "heartbeat error")
    except asyncio.CancelledError:
      return
    except aiohttp.ClientConnectionResetError:
      await self.exception_catcher.set_v(ExceptionCatcher2.RECONNECT, 4000, "heartbeat worker error (ClientConnectionResetError)")
    except Exception as e:
      self.logger.exception(f"Application error | reason: {str(e)}")
      await self.exception_catcher.set_v(ExceptionCatcher2.STOP, 1000, "heartbeat worker error")
##### HEARTBEAT #####