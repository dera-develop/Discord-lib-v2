from logging import getLogger
import asyncio
import aiohttp

from discord_lib2.objects.resources import LOGGING_MASTER_NAME
from .connection import WebsocketSingleConnection

class ConnectionDuplicatedError(Exception):
  def __init__(self, name: str) -> None:
    super().__init__(f"connection {name!r} duplicated")

class UnknownConnectionError(Exception):
  def __init__(self, name: str) -> None:
    super().__init__(f"unknown connection: {name!r}")

class _Connections:
  def __init__(self, connection: WebsocketSingleConnection) -> None:
    self.task: asyncio.Task|None = None
    self.connection = connection

class WebsocketManager:
  def __init__(self, timeout: int, proxy: str|None) -> None:
    self.__logger = getLogger(f"{LOGGING_MASTER_NAME}.ws-manager")
    self.__connections: dict[str, _Connections] = {}
    self.__session: aiohttp.ClientSession|None = None
    self.__session_timeout = aiohttp.ClientTimeout(total=timeout)
    self.__proxy = proxy

  async def add_and_start_connection(self, name: str, connection: WebsocketSingleConnection):
    if self.__session is None: self.__session = aiohttp.ClientSession(timeout=self.__session_timeout)
    if name in self.__connections: raise ConnectionDuplicatedError(name)
    self.__connections[name] = _Connections(connection)
    self.__connections[name].task = await connection.start_session_loop(self.__session, self.__proxy)

  async def stop_and_delete_connection(self, name: str):
    if name not in self.__connections: self.__logger.error(f"unknown connection {name!r}")
    await self.__stop_task(self.__connections[name].task)
    self.__connections.pop(name)

  async def __stop_task(self, task: asyncio.Task|None):
    if task:
      try:
        task.cancel()
        await task
      except asyncio.CancelledError:
        pass

  def get_connection(self, name: str):
    if name not in self.__connections: raise UnknownConnectionError(name)
    return self.__connections[name]

  def get_connection_closed(self, name: str):
    if name not in self.__connections: raise UnknownConnectionError(name)
    return self.__connections[name].connection.get_closed()

  async def stop_all_connection(self):
    for k in self.__connections.keys():
      task = self.__connections[k].task
      await self.__stop_task(task)
      self.__logger.info(f"connection colsed | name: {k}")
    await self.__session.close()  #type: ignore