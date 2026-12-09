from logging import Logger
from typing import Any

from discord_lib2.cache.data.core import DataCacheVault
from discord_lib2.handler.cache_update.base_class import CacheUpdateBase, HTTPcontroller

class CacheWebhook(CacheUpdateBase):
  def __init__(self, logger: Logger, data_cache: DataCacheVault, http_controller: HTTPcontroller) -> None:
    super().__init__(logger, data_cache, http_controller)
    self.event_functions = {
      "WEBHOOKS_UPDATE": self.webhooks_update
    }

  async def webhooks_update(self, event_data: dict[str, Any]):
    pass