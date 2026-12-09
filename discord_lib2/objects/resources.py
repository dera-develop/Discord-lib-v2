from logging import Logger

from discord_lib2.cache.data.core import DataCacheVault
from discord_lib2.objects.gateway.user_request import GatewayRequest
from discord_lib2.objects.http_request.user_request import HttpRequest
from discord_lib2.logger import Logger as MLogger
from discord_lib2.logger import LOGGER_MASTER_NAME
from discord_lib2.runtime.exception_catcher import ExceptionCatcher

class UserEventResources:
  def __init__(self, gateway_request: GatewayRequest, http_api: HttpRequest, data_cache: DataCacheVault, logger: MLogger, runtime_exc_c: ExceptionCatcher) -> None:
    self.gateway = gateway_request
    self.http_api = http_api
    self.cache = data_cache
    self.logger = logger.get_child("UserEvent")
    self.__exception_catcher = runtime_exc_c

  async def stop_bot(self):
    await self.__exception_catcher.set_v(ExceptionCatcher.STOP, "user event shutdown")
    
class UserTerminalCommandResources:
  def __init__(self, gateway_request: GatewayRequest, http_api: HttpRequest, data_cache: DataCacheVault, logger: Logger, runtime_exc_c: ExceptionCatcher) -> None:
    self.gateway = gateway_request
    self.http_api = http_api
    self.cache = data_cache
    self.logger = logger
    self.__exception_catcher = runtime_exc_c

  async def stop_bot(self):
    await self.__exception_catcher.set_v(ExceptionCatcher.STOP, "user terminal command shutdown")
    
class ApplicationCommandResources:
  def __init__(self, gateway_request: GatewayRequest, http_api: HttpRequest, data_cache: DataCacheVault, logger: MLogger, runtime_exc_c: ExceptionCatcher) -> None:
    self.gateway = gateway_request
    self.http_api = http_api
    self.cache = data_cache
    self.logger = logger.get_child("AppCom")
    self.__exception_catcher = runtime_exc_c

  async def stop_bot(self):
    await self.__exception_catcher.set_v(ExceptionCatcher.STOP, "application command shutdown")

LOGGING_MASTER_NAME = LOGGER_MASTER_NAME