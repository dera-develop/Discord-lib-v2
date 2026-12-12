import asyncio
from logging import getLogger
from typing import Callable, Any, Awaitable

from discord_lib2.logger import LOGGER_MASTER_NAME
from discord_lib2.network.gateway.event_gateway import DispatchEventData
from discord_lib2.cache.system.channel_index import ChannelIndex
from .event_key_resolver import resolve

class SingleWorker:
  def __init__(self, name: str, cache_functions: dict[str, Callable[[dict], Awaitable[None]]], lib_task_functions: dict[str, Callable], user_event_functions: dict[str, Callable] = {}) -> None:
    self.cache_functions = cache_functions
    self.lib_task_functions = lib_task_functions
    self.user_event_functions = user_event_functions
    self.logger = getLogger(f"{LOGGER_MASTER_NAME}.handler.worker.{name}")
    self.queue: asyncio.Queue[DispatchEventData] = asyncio.Queue()

  async def start(self):
    return asyncio.create_task(self.__worker())

  async def put_queue(self, data: DispatchEventData):
    await self.queue.put(data)

  async def __worker(self):
    try:
      while True:
        dispatch_data = await self.queue.get()
        await self.__task_trigger(dispatch_data)
    except asyncio.CancelledError:
      return
    except Exception as e:
      self.logger.exception(f"dispatch worker error | reason: {str(e)}")

  async def __task_trigger(self, dispatch_data: DispatchEventData):
    await self.__run_task(dispatch_data.data, dispatch_data.name, self.cache_functions, "cache_update", True)
    await self.__run_task(dispatch_data.data, dispatch_data.name, self.lib_task_functions, "task")
    await self.__run_task(dispatch_data.data, dispatch_data.name, self.user_event_functions, "user_event", True)

  async def __run_task(self, event_data: dict[str, Any], event_name: str, function_dict: dict[str, Callable], log_task_name: str, unknown_error: bool=False):
    if event_name in function_dict:
      try:
        await function_dict[event_name](event_data)
      except Exception as e:
        self.logger.exception(f"event execution error | task: {log_task_name} | reason: {str(e)}")
    elif unknown_error:
      self.logger.error(f"unknown event | task: {log_task_name} | event: {event_name}")

class Worker:
  def __init__(self, task: asyncio.Task, worker: SingleWorker) -> None:
    self.task = task
    self.worker = worker

class ParallelWorkerManager:
  def __init__(self, cache_functions: dict[str, Callable[[dict], Awaitable[None]]], lib_task_functions: dict[str, Callable], user_event_functions: dict[str, Callable] = {}) -> None:
    self.__cache_functions = cache_functions
    self.__lib_task_functions = lib_task_functions
    self.__user_event_functions = user_event_functions
    self.__logger = getLogger(f"{LOGGER_MASTER_NAME}.handler.worker-manager")
    self.__workers: dict[str, Worker] = {}

  async def __add_worker(self, name: str):
    if name not in self.__workers:
      worker = SingleWorker(name, self.__cache_functions, self.__lib_task_functions, self.__user_event_functions)
      task = await worker.start()
      self.__workers[name] = Worker(task, worker)

  async def put_data(self, name: str, data: DispatchEventData):
    await self.__add_worker(name)
    await self.__workers[name].worker.put_queue(data)

  async def __cancel_worker(self, task: asyncio.Task):
    if task:
      try:
        task.cancel()
        await task
      except asyncio.CancelledError:
        pass

  async def stop_workers(self):
    for k in self.__workers.keys():
      await self.__cancel_worker(self.__workers[k].task)
class EventDispatcher:
  def __init__(self, getter: Callable[..., Awaitable[DispatchEventData]], channel_index: ChannelIndex) -> None:
    self.cache_functions: dict[str, Callable[[dict], Awaitable[None]]] = {}
    self.lib_task_functions: dict[str, Callable] = {}
    self.user_event_functions: dict[str, Callable] = {}
    self.logger = getLogger(f"{LOGGER_MASTER_NAME}.handler.dispatcher")
    self.queue_getter = getter
    self.channel_index = channel_index
    self.worker_manager = ParallelWorkerManager(self.cache_functions, self.lib_task_functions, self.user_event_functions)

  def regist_cache_functions(self, functions: dict[str, Callable]):
    for k, f in functions.items():
      self.cache_functions[k] = f

  def regist_user_event_functions(self, functions: dict[str, Callable]):
    for k, f in functions.items():
      self.user_event_functions[k] = f

  def regist_lib_task_functions(self, functions: dict[str, Callable]):
    for k, f in functions.items():
      self.lib_task_functions[k] = f

  async def __worker(self):
    self.logger.info(f"task started | name: handler.dispatch-worker")
    while True:
      try:
        dispatch_data = await self.queue_getter()
        worker_info = resolve(self.logger, dispatch_data.name, dispatch_data.data, self.channel_index)
        if worker_info.system:
          worker_name = "session_system"
        elif worker_info.single:
          worker_name = "single"
        else:
          worker_name = worker_info.guild_id
        await self.worker_manager.put_data(worker_name, dispatch_data)
      except asyncio.CancelledError:
        await self.worker_manager.stop_workers()
        return
      except Exception as e:
        self.logger.exception(f"dispatch worker error | reason: {str(e)}")

  def start(self):
    self.task_worker = asyncio.create_task(self.__worker())

  async def stop(self):
    if self.task_worker:
      try:
        self.task_worker.cancel()
        await self.task_worker
      except asyncio.CancelledError:
        pass
      finally:
        self.logger.info(f"task stopped | name: handler.dispatch-worker")