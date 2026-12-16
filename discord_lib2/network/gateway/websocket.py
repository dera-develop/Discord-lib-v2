import asyncio
import aiohttp
import json
import zlib
from typing import Any, Callable
from logging import Logger

from .exception_catcher import ExceptionCatcher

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
  def __init__(self, logger: Logger, exception_catcher: ExceptionCatcher, compress: bool, send_rate: int) -> None:
    self.logger = logger
    self.exception_catcher = exception_catcher
    self.compress = compress
    self.send_rate = send_rate

    self.ws_connection: aiohttp.ClientWebSocketResponse|None = None

    self.send_queue = asyncio.Queue()
    self.recv_queue = asyncio.Queue()

    self.__task_rate_controller: asyncio.Task|None = None
    self.__task_recv: asyncio.Task|None = None
    self.__task_send: asyncio.Task|None = None

    self.additional_tasks: dict[str, asyncio.Task|None] = {}

    self.send_bucket = 0

    self.last_sequence: int|None = None

  async def connect(self, session: aiohttp.ClientSession, url: str, proxy: str|None) -> bool:
    #self.send_queue = asyncio.Queue()
    #self.recv_queue = asyncio.Queue()
    self.logger.info(f"try connection | target: {url}")
    if self.ws_connection is not None:
      self.logger.error(f"already connected | try reconnection")
      await self.exception_catcher.set_v(ExceptionCatcher.RECONNECT, 4000, "try reconnect")
      while True: await asyncio.sleep(1)
    try:
      self.ws_connection = await session.ws_connect(url, proxy=proxy)
      await self.__run_base_task()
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

  async def get_recv(self) -> RecvData:
    data: dict = await self.recv_queue.get()
    data_obj = RecvData(data)
    if data_obj.s is not None:
      self.last_sequence = data_obj.s
    self.recv_queue.task_done()
    return data_obj

  async def send(self, data: dict):
    await self.send_queue.put(json.dumps(data))

  async def __run_base_task(self):
    if self.__task_rate_controller is not None: raise WebsocketTaskError("task rate controller is already running")
    if self.__task_recv is not None:            raise WebsocketTaskError("task receive worker is already running")
    if self.__task_send is not None:            raise WebsocketTaskError("task send worker is already running")
    self.__task_rate_controller = asyncio.create_task(self.__worker_sendrate_controller())
    self.__task_recv = asyncio.create_task(self.__worker_recv())
    self.__task_send = asyncio.create_task(self.__worker_send())

  def start_task(self, task_function: Callable, name: str):
    if name in self.additional_tasks:
      self.logger.error(f"task registory error | task")
    self.additional_tasks[name] = asyncio.create_task(task_function())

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
      await self.exception_catcher.set_v(ExceptionCatcher.RECONNECT, 4000, "send worker error (ClientConnectionResetError)")
    except Exception as e:
      self.logger.exception(f"Application error | reason: {str(e)}")
      await self.exception_catcher.set_v(ExceptionCatcher.STOP, 1000, "send worker error")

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
      await self.exception_catcher.set_v(ExceptionCatcher.STOP, 1000, "sendrate controller error")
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
            await self.exception_catcher.set_v(ExceptionCatcher.RECONNECT, 4000, "received non-binary data")
            while True:
              await asyncio.sleep(1)
        else:
          await self.recv_queue.put(recv_raw.json())
    except asyncio.CancelledError:
      return
    except Exception as e:
      self.logger.exception(f"Application error | reason: {str(e)}")
      await self.exception_catcher.set_v(ExceptionCatcher.STOP, 1000, "recieve worker error")
##### RECEIVE #####