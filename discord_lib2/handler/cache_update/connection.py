from logging import Logger
from typing import Any

from discord_lib2.cache.data.guild import Guild
from discord_lib2.cache.data.core import DataCacheVault
from discord_lib2.cache.system.system import SystemCacheVault
from discord_lib2.handler.cache_update.base_class import HTTPcontroller, CacheUpdateBase
from discord_lib2.network.gateway.event_gateway import EventGateway

from discord_lib2.objects.gateway import request_payload
from discord_lib2.objects.types import snowflake

class CacheConnection(CacheUpdateBase):
  def __init__(self, logger: Logger, data_cache: DataCacheVault, http_controller: HTTPcontroller, system_cache: SystemCacheVault, event_ws_con: EventGateway) -> None:
    super().__init__(logger, data_cache, http_controller)
    self.system_cache = system_cache
    self.event_ws_con = event_ws_con
    self.event_functions = {
      "READY"   : self.ready,
      "RESUMED" : self.resumed,
      "__LIB_CLOSE_WEBSOCKET": self.close_gateway
    }

  def __update_system_cache(self, event_data: dict[str, Any]):
    self.event_ws_con.set_next_session_url(event_data["resume_gateway_url"])
    self.system_cache.resume.session_id = event_data["session_id"]

  async def __request_guildmembers(self, guild_id: snowflake):
    req_data = request_payload.RequestGuildMembers(guild_id, 0, "", True)
    await self.event_ws_con.send_data(req_data.get())

  async def __init_guild_cache(self, event_data: dict[str, Any]):
    for u_guild in event_data["guilds"]:
      self.data_cache.data.guilds[u_guild["id"]] = Guild()
      self.data_cache.data.guilds[u_guild["id"]].id = u_guild["id"]
      self.data_cache.data.guilds[u_guild["id"]].unavailable = u_guild["unavailable"]
      if u_guild["unavailable"]:
        await self.__request_guildmembers(u_guild["id"])

  async def ready(self, event_data: dict[str, Any]):
    self.__update_system_cache(event_data)
    await self.__init_guild_cache(event_data)


  async def resumed(self, event_data: dict[str, Any]):
    return

  async def close_gateway(self, event_data: dict[str, Any]):
    pass