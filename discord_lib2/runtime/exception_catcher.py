from typing import ClassVar
import asyncio

from discord_lib2.logger import Logger

class StopConnection(Exception):
  def __init__(self) -> None:
    super().__init__()

class ReConnection(Exception):
  def __init__(self) -> None:
    super().__init__()

class ExceptionInformation:
  def __init__(self, name: str, log: str) -> None:
    self.name = name
    self.log = log

class ExceptionCatcher:
  RECONNECT: ClassVar[str] = "reconnect"
  STOP: ClassVar[str] = "stop"

  def __init__(self, logger: Logger) -> None:
    self.logger = logger.get_child("runtime.exc-c")
    self.exception_queue: asyncio.Queue[ExceptionInformation] = asyncio.Queue()
    self.exception_funcs = {
      self.RECONNECT: self.__reconnect_exception,
      self.STOP     : self.__stop_exception
    }

  async def reset_queue(self):
    while not self.exception_queue.empty():
      self.exception_queue.get_nowait()

  async def set_v(self, name: str, log: str):
    data = ExceptionInformation(name, log)
    await self.exception_queue.put(data)

  def get_v(self):
    try:
      data = self.exception_queue.get_nowait()
    except asyncio.QueueEmpty:
      return
    self.logger.warning(f"catched exception | name: {data.name} msg: {data.log}")
    self.exception_funcs[data.name]()

  def __stop_exception(self):
    raise StopConnection()

  def __reconnect_exception(self):
    raise ReConnection()