from discord_lib2.cache.system.resume import Resume
from discord_lib2.cache.system.gateway import Gateway
from discord_lib2.cache.system.channel_index import ChannelIndex

class SystemCacheVault:
  bot_token: str
  bot_intents: int
  os_type: str
  shard: list[int] | None = None
  large_threshold: int | None = None
  compress: bool | None = None
  proxy: str | None=None

  resume  = Resume()
  gateway = Gateway()
  channel_index = ChannelIndex()