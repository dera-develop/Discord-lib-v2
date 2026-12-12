from logging import Logger
from typing import Callable

from discord_lib2.cache.system.channel_index import ChannelIndex

class ResolvedData:
  def __init__(self, guild_id: str="", system: bool=False, single: bool=False) -> None:
    self.guild_id = guild_id
    self.system = system
    self.single = single

def __single_task_resolver(raw_data: dict, channel_index: ChannelIndex, channel_id_key: str):
  return ResolvedData(single=True)

def __channel_resolver(raw_data: dict, channel_index: ChannelIndex, channel_id_key: str):
  channel_id = raw_data[channel_id_key]
  guild_id = channel_index.get(channel_id)
  if guild_id is None:
    return ResolvedData(single=True)
  else:
    return ResolvedData(guild_id=guild_id)

#   - key:      search guild_id path
#   - resolver: if searched value is None, execute this resolver function
#   - system:   system single task
#   - single:   this event is single task
__resolve_source: dict[str, dict[str, str|Callable[[dict, ChannelIndex, str], ResolvedData]|bool]] = {
  "READY":    {"system": True},
  "RESUMED":  {"system": True},
  "AUTO_MODERATION_RULE_CREATE": {"key": "guild_id"},
  "AUTO_MODERATION_RULE_UPDATE": {"key": "guild_id"},
  "AUTO_MODERATION_RULE_DELETE": {"key": "guild_id"},
  "AUTO_MODERATION_ACTION_EXECUTION": {"key": "guild_id"},
  "CHANNEL_CREATE": {"key": "guild_id", "resolver": __channel_resolver, "ch_key": "id"},
  "CHANNEL_UPDATE": {"key": "guild_id", "resolver": __channel_resolver, "ch_key": "id"},
  "CHANNEL_DELETE": {"key": "guild_id", "resolver": __channel_resolver, "ch_key": "id"},
  "CHANNEL_INFO":   {"key": "guild_id"},
  "VOICE_CHANNEL_STATUS_UPDATE": {"key": "guild_id"},
  "VOICE_CHANNEL_START_TIME_UPDATE": {"key": "guild_id"},
  "THREAD_CREATE": {"key": "guild_id", "resolver": __channel_resolver, "ch_key": "id"},
  "THREAD_UPDATE": {"key": "guild_id", "resolver": __channel_resolver, "ch_key": "id"},
  "THREAD_DELETE": {"key": "guild_id"},
  "THREAD_LIST_SYNC": {"key": "guild_id"},
  "THREAD_MEMBER_UPDATE": {"key": "guild_id"},
  "THREAD_MEMBERS_UPDATE": {"key": "guild_id"},
  "CHANNEL_PINS_UPDATE": {"key": "guild_id", "resolver": __channel_resolver},
  "ENTITLEMENT_CREATE": {"key": "guild_id", "resolver": __single_task_resolver},
  "ENTITLEMENT_UPDATE": {"key": "guild_id", "resolver": __single_task_resolver},
  "ENTITLEMENT_DELETE": {"key": "guild_id", "resolver": __single_task_resolver},
  "GUILD_CREATE": {"key": "id"},
  "GUILD_UPDATE": {"key": "id"},
  "GUILD_DELETE": {"key": "id"},
  "GUILD_AUDIT_LOG_ENTRY_CREATE": {"key": "guild_id"},
  "GUILD_BAN_ADD": {"key": "guild_id"},
  "GUILD_BAN_REMOVE": {"key": "guild_id"},
  "GUILD_EMOJIS_UPDATE": {"key": "guild_id"},
  "GUILD_STICKERS_UPDATE": {"key": "guild_id"},
  "GUILD_INTEGRATIONS_UPDATE": {"key": "guild_id"},
  "GUILD_MEMBER_ADD": {"key": "guild_id"},
  "GUILD_MEMBER_REMOVE": {"key": "guild_id"},
  "GUILD_MEMBER_UPDATE": {"key": "guild_id"},
  "GUILD_MEMBERS_CHUNK": {"key": "guild_id"},
  "GUILD_ROLE_CREATE": {"key": "guild_id"},
  "GUILD_ROLE_UPDATE": {"key": "guild_id"},
  "GUILD_ROLE_DELETE": {"key": "guild_id"},
  "GUILD_SCHEDULED_EVENT_CREATE": {"key": "guild_id"},
  "GUILD_SCHEDULED_EVENT_UPDATE": {"key": "guild_id"},
  "GUILD_SCHEDULED_EVENT_DELETE": {"key": "guild_id"},
  "GUILD_SCHEDULED_EVENT_USER_ADD": {"key": "guild_id"},
  "GUILD_SCHEDULED_EVENT_USER_REMOVE": {"key": "guild_id"},
  "GUILD_SOUNDBOARD_SOUND_CREATE": {"key": "guild_id", "resolver": __single_task_resolver},
  "GUILD_SOUNDBOARD_SOUND_UPDATE": {"key": "guild_id", "resolver": __single_task_resolver},
  "GUILD_SOUNDBOARD_SOUND_DELETE": {"key": "guild_id"},
  "GUILD_SOUNDBOARD_SOUNDS_UPDATE": {"key": "guild_id"},
  "SOUNDBOARD_SOUNDS": {"key": "guild_id"},
  "INTEGRATION_CREATE": {"key": "guild_id"},
  "INTEGRATION_UPDATE": {"key": "guild_id"},
  "INTEGRATION_DELETE": {"key": "guild_id"},
  "INVITE_CREATE": {"key": "guild_id", "resolver": __channel_resolver},
  "INVITE_DELETE": {"key": "guild_id", "resolver": __channel_resolver},
  "MESSAGE_CREATE": {"key": "guild_id", "resolver": __channel_resolver},
  "MESSAGE_UPDATE": {"key": "guild_id", "resolver": __channel_resolver},
  "MESSAGE_DELETE": {"key": "guild_id", "resolver": __channel_resolver},
  "MESSAGE_DELETE_BULK": {"key": "guild_id", "resolver": __channel_resolver},
  "MESSAGE_REACTION_ADD": {"key": "guild_id", "resolver": __channel_resolver},
  "MESSAGE_REACTION_REMOVE": {"key": "guild_id", "resolver": __channel_resolver},
  "MESSAGE_REACTION_REMOVE_ALL": {"key": "guild_id", "resolver": __channel_resolver},
  "MESSAGE_REACTION_REMOVE_EMOJI": {"key": "guild_id", "resolver": __channel_resolver},
  "PRESENCE_UPDATE": {"key": "guild_id"},
  "TYPING_START": {"key": "guild_id", "resolver": __channel_resolver},
  "USER_UPDATE": {"single": True},
  "VOICE_CHANNEL_EFFECT_SEND": {"key": "guild_id"},
  "VOICE_STATE_UPDATE": {"key": "guild_id", "resolver": __channel_resolver},
  "VOICE_SERVER_UPDATE": {"key": "guild_id"},
  "WEBHOOKS_UPDATE": {"key": "guild_id"},
  "INTERACTION_CREATE": {"key": "guild_id", "resolver": __single_task_resolver},
  "STAGE_INSTANCE_CREATE": {"key": "guild_id"},
  "STAGE_INSTANCE_UPDATE": {"key": "guild_id"},
  "STAGE_INSTANCE_DELETE": {"key": "guild_id"},
  "SUBSCRIPTION_CREATE": {"single": True},
  "SUBSCRIPTION_UPDATE": {"single": True},
  "SUBSCRIPTION_DELETE": {"single": True},
  "MESSAGE_POLL_VOTE_ADD": {"key": "guild_id", "resolver": __channel_resolver},
  "MESSAGE_POLL_VOTE_REMOVE": {"key": "guild_id", "resolver": __channel_resolver},
  "__LIB_CLOSE_WEBSOCKET": {"system": True}
}

def resolve(logger: Logger, event_name: str, event_raw_data: dict, channel_index: ChannelIndex) -> ResolvedData:
  resolve_data = __resolve_source.get(event_name)
  if resolve_data is None:
    logger.error(f"key resolve error | unknown event {event_name!r}")
    return ResolvedData(single=True)
  if resolve_data.get("system"): return ResolvedData(system=True)
  if resolve_data.get("single"): return ResolvedData(single=True)
  key = resolve_data.get("key")
  func = resolve_data.get("resolver")
  value = event_raw_data.get(key)
  ch_key = resolve_data.get("ch_key", "channel_id")
  if value is None:
    if isinstance(func, Callable) and isinstance(ch_key, str):
      return func(event_raw_data, channel_index, ch_key)
    else:
      return ResolvedData(single=True)
  else:
    return ResolvedData(guild_id=value)