from logging import Logger
from typing import Any

from discord_lib2.cache.data.core import DataCacheVault
from discord_lib2.handler.cache_update.base_class import CacheUpdateBase, HTTPcontroller

class CacheSubscription(CacheUpdateBase):
  def __init__(self, logger: Logger, data_cache: DataCacheVault, http_controller: HTTPcontroller) -> None:
    super().__init__(logger, data_cache, http_controller)
    self.event_functions = {
      "SUBSCRIPTION_CREATE": self.subscription_create,
      "SUBSCRIPTION_UPDATE": self.subscription_update,
      "SUBSCRIPTION_DELETE": self.subscription_delete
    }

  async def subscription_create(self, event_data: dict[str, Any]):
    pass

  async def subscription_update(self, event_data: dict[str, Any]):
    pass

  async def subscription_delete(self, event_data: dict[str, Any]):
    pass