from logging import getLogger
from dacite import from_dict
import platform
import asyncio

from ..logger import Logger
from ..event import GatewayEvent
from ..command.terminal_command import TerminalCommand
from ..command.application_command import GlobalApplicationCommand, GuildApplicationCommand
from ..logger import LOGGER_MASTER_NAME
from ..objects.resources import UserEventResources, ApplicationCommandResources
from ..objects.gateway import recv_event_object
from ..cache.system.system import SystemCacheVault
from ..cache.data.core import DataCacheVault
from ..network.http_request.request_loader import RequestLoader
from ..network.http_request.http import HttpRequestController, RequestFailedError
from ..network.gateway.manager import WebsocketManager
from ..network.gateway.event_gateway import EventGateway
from ..handler.core import EventHandlerCore
from ..objects.http_request.user_request import HttpRequest
from ..objects.gateway.user_request import GatewayRequest

from .terminal import TerminalRT
from .exception_catcher import ExceptionCatcher, ReConnection, StopConnection

from ..objects.http_request.body import (
  b_application,
  b_gateway
)
from ..command.appcom_updator import update_appcom

class FailedGetCurrentApplicationError(Exception):
  def __init__(self, reason) -> None:
    super().__init__(reason)
    self.reason = str(reason)

class FailedGetGatewayError(Exception):
  def __init__(self, reason) -> None:
    super().__init__(reason)
    self.reason = str(reason)

class Runtime:
  EVENT_WS_CONNECTION = "main-event"
  def __init__(self, logger: Logger, bot_token: str, bot_intent: int, user_event: GatewayEvent, terminal_command: TerminalCommand, application_commands: dict, proxy: str|None) -> None:
    self.logger = getLogger(f"{LOGGER_MASTER_NAME}.Runtime")
    self.logger_master = logger
    
    self.system_cache = SystemCacheVault()
    self.data_cache = DataCacheVault()
    self.system_cache.bot_token = bot_token
    self.system_cache.bot_intents = bot_intent
    self.system_cache.os_type = platform.system()
    self.system_cache.proxy = proxy

    self.exception_catcher = ExceptionCatcher(logger)

    self.application_commands = application_commands
    self.ac_global: dict[str, GlobalApplicationCommand] = application_commands["globals"]
    self.ac_guild: dict[str, dict[str, GuildApplicationCommand]] = application_commands["guilds"]

    self.user_event = user_event

    self.terminal_controller = TerminalRT(
      logger,
      self.exception_catcher,
      terminal_command
    )
    self.httpapi_request_loader = RequestLoader(logger)
    self.httpapi_request_controller = HttpRequestController(
      self.system_cache,
      logger
    )
    self.ws_manager = WebsocketManager(10, proxy)

  async def __start_base_workers(self):
    await self.terminal_controller.start()
    await self.httpapi_request_controller.request_worker_start()

  async def __stop_base_workers(self):
    await self.httpapi_request_controller.request_worker_stop()
    await self.terminal_controller.stop()

  async def __get_current_application(self) -> recv_event_object.Application:
    self.logger.info("get current applicatoin")
    req_data = self.httpapi_request_loader.load_request(b_application.GetCurrentApplication())
    try:
      res = await self.httpapi_request_controller.add_request(req_data)
    except RequestFailedError as e:
      raise FailedGetCurrentApplicationError(e.name)
    if not res.ok:
      raise FailedGetCurrentApplicationError(res.json)
    return from_dict(recv_event_object.Application, res.json)

  async def __get_gateway_url(self) -> str:
    self.logger.info("get gateway url")
    req_data = self.httpapi_request_loader.load_request(b_gateway.GetGateway())
    try:
      res = await self.httpapi_request_controller.add_request(req_data)
    except RequestFailedError as e:
      raise FailedGetGatewayError(e.name)
    if not res.ok:
      raise FailedGetGatewayError(res.json)
    gateway_url = res.json.get("url")
    if gateway_url is None:
      raise FailedGetGatewayError("url payload is None")
    return gateway_url

  async def __listen_terminal(self):
    while True:
      try:
        while True:
          await self.terminal_controller.tc_execution()
          self.exception_catcher.get_v()
          await asyncio.sleep(0.1)
      except StopConnection:
        await self.ws_manager.stop_all_connection()
        return
      except ReConnection:
        await self.event_connection.reconnect("terminal reconnect")
      except asyncio.CancelledError:
        self.logger.warning(f"inputted SIGINT, system syutdown")
        await self.ws_manager.stop_all_connection()
        return

  async def boot(self):
    await self.__start_base_workers()

    try:
      self.data_cache.data.application = await self.__get_current_application()
    except FailedGetCurrentApplicationError as e:
      self.logger.error(f"failed get current application | reason: {e}")
      await self.__stop_base_workers()
      return

    try:
      gateway_url = await self.__get_gateway_url()
    except FailedGetGatewayError as e:
      self.logger.error(f"failed get gateway url | reason: {e}")
      await self.__stop_base_workers()
      return

    await update_appcom(
      self.logger,
      self.httpapi_request_loader,
      self.httpapi_request_controller,
      self.data_cache.data.application.id,
      list(self.ac_global.values())
    )

    self.event_connection = EventGateway(self.EVENT_WS_CONNECTION, gateway_url, self.system_cache)
    user_event_resources = UserEventResources(
      GatewayRequest(self.event_connection),
      HttpRequest(self.httpapi_request_controller, self.httpapi_request_loader),
      self.data_cache,
      self.logger_master,
      self.exception_catcher
    )
    appcom_resources = ApplicationCommandResources(
      GatewayRequest(self.event_connection),
      HttpRequest(self.httpapi_request_controller, self.httpapi_request_loader),
      self.data_cache,
      self.logger_master,
      self.exception_catcher
    )
    self.terminal_controller.gen_resources(
      GatewayRequest(self.event_connection),
      HttpRequest(self.httpapi_request_controller, self.httpapi_request_loader),
      self.data_cache
    )
    event_handler = EventHandlerCore(
      self.logger_master,
      self.data_cache,
      self.system_cache,
      self.httpapi_request_controller,
      self.httpapi_request_loader,
      self.event_connection,
      user_event_resources,
      appcom_resources,
      self.application_commands,
      self.user_event
    )

    await event_handler.start()
    task_terminal = asyncio.create_task(self.__listen_terminal())
    await self.ws_manager.add_and_start_connection(self.EVENT_WS_CONNECTION, self.event_connection)
    await task_terminal
    try:
      task_terminal.cancel()
      await task_terminal
    except:
      pass
    await self.__stop_base_workers()
    self.logger.info("system shutdowned")