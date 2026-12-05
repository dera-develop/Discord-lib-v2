from __future__ import annotations

from .base import (
  DataCacheBase,
  DataUpdator,
  NormalizedRule,
  snowflake,
  ISO8601timestamp,
  Missing,
  MISSING
)
from . import user as f_user

## ROLE ##
class Role(DataCacheBase):
  id: snowflake
  name: str
  color: int
  colors: RoleColors
  hoist: bool
  icon: str | None | Missing = MISSING
  unicode_emoji: str | None | Missing = MISSING
  position: int
  permissions: str
  managed: bool
  mentionable: bool
  tags: RoleTags | Missing = MISSING
  flags: int
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("id")
    updator.set_raw("name")
    updator.set_raw("color")
    updator.set_class("colors", RoleColors)
    updator.set_raw("hoist")
    updator.set_raw("icon")
    updator.set_raw("unicode_emoji")
    updator.set_raw("position")
    updator.set_raw("permissions")
    updator.set_raw("managed")
    updator.set_raw("mentionable")
    updator.set_class("tags", RoleTags)
    updator.set_raw("flags")

class RoleColors(DataCacheBase):
  primary_color: int
  secondary_color: int | None
  tertiary_color: int | None
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("primary_color")
    updator.set_raw("secondary_color")
    updator.set_raw("tertiary_color")

class RoleTags(DataCacheBase):
  bot_id: snowflake | Missing = MISSING
  integration_id: snowflake | Missing = MISSING
  premium_subscriber: None | Missing = MISSING
  subscription_listing_id: snowflake | Missing = MISSING
  available_for_purchase: None | Missing = MISSING
  guild_connections: None | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("bot_id")
    updator.set_raw("integration_id")
    updator.set_raw("premium_subscriber")
    updator.set_raw("subscription_listing_id")
    updator.set_raw("available_for_purchase")
    updator.set_raw("guild_connections")
## ROLE ##

## EMOJI ##
class Emoji(DataCacheBase):
  _REPLACE_MAPPING = [
    NormalizedRule("user", "id")
  ]
  id: snowflake | None
  name: str | None
  roles: list[snowflake] | Missing = MISSING
  user: snowflake | Missing = MISSING  # user_id
  require_colons: bool | Missing = MISSING
  managed: bool | Missing = MISSING
  animated: bool | Missing = MISSING
  available: bool | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("id")
    updator.set_raw("name")
    updator.set_raw("roles")
    updator.set_raw("user")
    updator.set_raw("require_colons")
    updator.set_raw("managed")
    updator.set_raw("animated")
    updator.set_raw("available")
## EMOJI ##

## WELCOME SCREEN ##
class WelcomeScreen(DataCacheBase):
  _REPLACE_MAPPING = [
    NormalizedRule("welcome_channels", "channel_id", to_dict=True)
  ]
  description: str | None
  welcome_channels: dict[snowflake, WelcomeScreenChannel]  # key: WelcomeScreenChannel.channel_id
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("description")
    updator.set_dict_object("welcome_channels", WelcomeScreenChannel)

class WelcomeScreenChannel(DataCacheBase):
  channel_id: snowflake
  description: str
  emoji_id: snowflake | None
  emoji_name: str | None
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("channel_id")
    updator.set_raw("description")
    updator.set_raw("emoji_id")
    updator.set_raw("emoji_name")
## WELCOME SCREEN ##

## STICKER ##
class Sticker(DataCacheBase):
  _REPLACE_MAPPING = [
      NormalizedRule("user", "id")
    ]
  id: snowflake
  pack_id: snowflake | Missing = MISSING
  name: str
  description: str | None
  tags: str
  type: int
  format_type: int
  available: bool | Missing = MISSING
  guild_id: snowflake | Missing = MISSING
  user: snowflake | Missing = MISSING  # user_id
  sort_value: int | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("id")
    updator.set_raw("pack_id")
    updator.set_raw("name")
    updator.set_raw("description")
    updator.set_raw("tags")
    updator.set_raw("type")
    updator.set_raw("type")
    updator.set_raw("format_type")
    updator.set_raw("available")
    updator.set_raw("guild_id")
    updator.set_raw("user")
    updator.set_raw("sort_value")
## STICKER ##

## INCIDENTS DATA ##
class IncidentsData(DataCacheBase):
  invites_disabled_until: ISO8601timestamp | None
  dms_disabled_until: ISO8601timestamp | None
  dm_spam_detected_at: ISO8601timestamp | None | Missing = MISSING
  raid_detected_at: ISO8601timestamp | None | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("invites_disabled_until")
    updator.set_raw("dms_disabled_until")
    updator.set_raw("dm_spam_detected_at")
    updator.set_raw("raid_detected_at")
## INCIDENTS DATA ##

## VOICE STATE ##
class VoiceState(DataCacheBase):
  _REPLACE_MAPPING = [
    NormalizedRule("member", "user.id")
  ]
  guild_id: snowflake | Missing = MISSING
  channel_id: snowflake | None
  user_id: snowflake
  member: snowflake | Missing = MISSING # guild_member_id(.user.id)
  session_id: str
  deaf: bool
  mute: bool
  self_deaf: bool
  self_mute: bool
  self_stream: bool | Missing = MISSING
  self_video: bool
  suppress: bool
  request_to_speak_timestamp: ISO8601timestamp | None
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("guild_id")
    updator.set_raw("channel_id")
    updator.set_raw("user_id")
    updator.set_raw("member")
    updator.set_raw("session_id")
    updator.set_raw("deaf")
    updator.set_raw("mute")
    updator.set_raw("self_deaf")
    updator.set_raw("self_mute")
    updator.set_raw("self_stream")
    updator.set_raw("self_video")
    updator.set_raw("suppress")
    updator.set_raw("request_to_speak_timestamp")
## VOICE STATE ##

## GUILD MEMBER ##
class GuildMember(DataCacheBase):
  _REPLACE_MAPPING = [
    NormalizedRule("user", "id")
  ]
  user: snowflake | Missing = MISSING # user_id (.id)
  nick: str | None | Missing = MISSING
  avatar: str | None | Missing = MISSING
  banner: str | None | Missing = MISSING
  roles: list[snowflake]
  joined_at: ISO8601timestamp | None
  premium_since: ISO8601timestamp | None | Missing = MISSING
  deaf: bool
  mute: bool
  flags: int
  pending: bool | Missing = MISSING
  permissions: str | Missing = MISSING
  communication_disabled_until: ISO8601timestamp | None | Missing = MISSING
  avatar_decoration_data: AvatarDecorationData | None | Missing = MISSING
  collectibles: Collectibles | None | Missing = MISSING
  # add
  voice_state: VoiceState | Missing = MISSING
  presence: Presence | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("user")
    updator.set_raw("nick")
    updator.set_raw("avatar")
    updator.set_raw("banner")
    updator.set_list("roles")
    updator.set_raw("joined_at")
    updator.set_raw("premium_since")
    updator.set_raw("deaf")
    updator.set_raw("mute")
    updator.set_raw("flags")
    updator.set_raw("pending")
    updator.set_raw("permissions")
    updator.set_raw("communication_disabled_until")
    updator.set_class("avatar_decoration_data", AvatarDecorationData)
    updator.set_class("collectibles", Collectibles)

class AvatarDecorationData(DataCacheBase):
  asset: str
  sku_id: snowflake
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("asset")
    updator.set_raw("sku_id")

class Collectibles(DataCacheBase):
  nameplate: Nameplate | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_class("nameplate", Nameplate)

class Nameplate(DataCacheBase):
  sku_id: snowflake
  asset: str
  label: str
  palette: str
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("sku_id")
    updator.set_raw("asset")
    updator.set_raw("label")
    updator.set_raw("palette")

class Presence(DataCacheBase):
  _REPLACE_MAPPING = [
    NormalizedRule("user", "id")
  ]
  user: snowflake # user_id (.id)
  guild_id: snowflake
  status: str
  activities: list[Activity]
  client_status: ClientStatus
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("user")
    updator.set_raw("guild_id")
    updator.set_raw("status")
    updator.set_list("activities", Activity)
    updator.set_class("client_status", ClientStatus)

class Activity(DataCacheBase):
  name: str
  type: int
  url: str | None | Missing = MISSING
  created_at: int
  timestamps: ActivityTimestamps | Missing = MISSING
  application_id: snowflake | Missing = MISSING
  status_display_type: int | None | Missing = MISSING
  details: str | None | Missing = MISSING
  details_url: str | None | Missing = MISSING
  state: str | None | Missing = MISSING
  state_url: str | None | Missing = MISSING
  emoji: ActivityEmoji | None | Missing = MISSING
  party: ActivityParty | Missing = MISSING
  assets: ActivityAssets | Missing = MISSING
  secrets: ActivitySecrets | Missing = MISSING
  instance: bool | Missing = MISSING
  flags: int | Missing = MISSING
  buttons: list[ActivityButtons] | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("name")
    updator.set_raw("type")
    updator.set_raw("url")
    updator.set_raw("created_at")
    updator.set_class("timestamps", ActivityTimestamps)
    updator.set_raw("application_id")
    updator.set_raw("status_display_type")
    updator.set_raw("details")
    updator.set_raw("details_url")
    updator.set_raw("state")
    updator.set_raw("state_url")
    updator.set_class("emoji", ActivityEmoji)
    updator.set_class("party", ActivityParty)
    updator.set_class("assets", ActivityAssets)
    updator.set_class("secrets", ActivitySecrets)
    updator.set_raw("instance")
    updator.set_raw("flags")
    updator.set_list("buttons", ActivityButtons)

class ActivityTimestamps(DataCacheBase):
  start: int | Missing = MISSING
  end: int | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("start")
    updator.set_raw("end")

class ActivityEmoji(DataCacheBase):
  name: str
  id: snowflake | Missing = MISSING
  animated: bool | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("name")
    updator.set_raw("id")
    updator.set_raw("animated")

class ActivityParty(DataCacheBase):
  id: str | Missing = MISSING
  size: list[int] | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("id")
    updator.set_list("size")

class ActivityAssets(DataCacheBase):
  large_image: str | Missing = MISSING
  large_text: str | Missing = MISSING
  large_url: str | Missing = MISSING
  small_image: str | Missing = MISSING
  small_text: str | Missing = MISSING
  small_url: str | Missing = MISSING
  invite_cover_image: str | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("large_image")
    updator.set_raw("large_text")
    updator.set_raw("large_url")
    updator.set_raw("small_image")
    updator.set_raw("small_text")
    updator.set_raw("small_url")
    updator.set_raw("invite_cover_image")

class ActivitySecrets(DataCacheBase):
  join: str | Missing = MISSING
  spectate: str | Missing = MISSING
  match: str | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("join")
    updator.set_raw("spectate")
    updator.set_raw("match")

class ActivityButtons(DataCacheBase):
  label: str
  url: str
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("label")
    updator.set_raw("url")

class ClientStatus(DataCacheBase):
  desktop: str | Missing = MISSING
  mobile: str | Missing = MISSING
  web: str | Missing = MISSING
  vr: str | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("desktop")
    updator.set_raw("mobile")
    updator.set_raw("web")
    updator.set_raw("vr")
## GUILD MEMBER ##

## THREAD ##
class Thread(DataCacheBase):
  _REPLACE_MAPPING = [
    NormalizedRule("permission_overwrites", "id", to_dict=True),
    NormalizedRule("recipients", "id", from_list=True),
    NormalizedRule("available_tags", "id", to_dict=True)
  ]
  id: snowflake
  type: int
  guild_id: snowflake | Missing = MISSING
  position: int | Missing = MISSING
  permission_overwrites: dict[snowflake, Overwrite] | Missing = MISSING # key: role_id or user_id (.id)
  name: str | None | Missing = MISSING
  topic: str | None | Missing = MISSING
  nsfw: bool | Missing = MISSING
  last_message_id: snowflake | None | Missing = MISSING
  bitrate: int | Missing = MISSING
  user_limit: int | Missing = MISSING
  rate_limit_per_user: int | Missing = MISSING
  recipients: list[snowflake] | Missing = MISSING # user_id (.id)
  icon: str | None | Missing = MISSING
  owner_id: snowflake | Missing = MISSING
  application_id: snowflake | None | Missing = MISSING
  managed: bool | Missing = MISSING
  parent_id: snowflake | None | Missing = MISSING
  last_pin_timestamp: ISO8601timestamp | None | Missing = MISSING
  rtc_region: str | None | Missing = MISSING
  video_quality_mode: int | Missing = MISSING
  message_count: int | Missing = MISSING
  member_count: int | Missing = MISSING
  thread_metadata: ThreadMetadata | Missing = MISSING
  member: ThreadMember | Missing = MISSING
  default_auto_archive_duration: int | Missing = MISSING
  permissions: str | Missing = MISSING
  app_permissions: str | Missing = MISSING
  flags: int | Missing = MISSING
  total_message_sent: int | Missing = MISSING
  available_tags: dict[snowflake, ForumTag] | Missing = MISSING # key: tag_id (.id)
  applied_tags: list[snowflake] | Missing = MISSING
  default_reaction_emoji: DefaultReaction | None | Missing = MISSING
  default_thread_rate_limit_per_user: int | Missing = MISSING
  default_sort_order: int | None | Missing = MISSING
  default_forum_layout: int | Missing = MISSING
  # add
  members: dict[snowflake, ThreadMember]
  status: str | None
  voice_start_time: int | None
  def __init__(self) -> None:
    super().__init__()
    self.members = {}
    self.status = None
    self.voice_start_time = None
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("id")
    updator.set_raw("type")
    updator.set_raw("guild_id")
    updator.set_raw("position")
    updator.set_dict_object("permission_overwrites", Overwrite) # key: role_id or user_id (.id)
    updator.set_raw("name")
    updator.set_raw("topic")
    updator.set_raw("nsfw")
    updator.set_raw("last_message_id")
    updator.set_raw("bitrate")
    updator.set_raw("user_limit")
    updator.set_raw("rate_limit_per_user")
    updator.set_list("recipients") # user_id (.id)
    updator.set_raw("icon")
    updator.set_raw("owner_id")
    updator.set_raw("application_id")
    updator.set_raw("managed")
    updator.set_raw("parent_id")
    updator.set_raw("last_pin_timestamp")
    updator.set_raw("rtc_region")
    updator.set_raw("video_quality_mode")
    updator.set_raw("message_count")
    updator.set_raw("member_count")
    updator.set_class("thread_metadata", ThreadMetadata)
    updator.set_class("member", ThreadMember)
    updator.set_raw("default_auto_archive_duration")
    updator.set_raw("permissions")
    updator.set_raw("app_permissions")
    updator.set_raw("flags")
    updator.set_raw("total_message_sent")
    updator.set_dict_object("available_tags", ForumTag) # key: tag_id (.id)
    updator.set_list("applied_tags")
    updator.set_class("default_reaction_emoji", DefaultReaction)
    updator.set_raw("default_thread_rate_limit_per_user")
    updator.set_raw("default_sort_order")
    updator.set_raw("default_forum_layout")

class Overwrite(DataCacheBase):
  id: snowflake
  type: int
  allow: str
  deny: str
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("id")
    updator.set_raw("type")
    updator.set_raw("allow")
    updator.set_raw("deny")

class ThreadMetadata(DataCacheBase):
  archived: bool
  auto_archive_duration: int
  archive_timestamp: ISO8601timestamp
  locked: bool
  invitable: bool | Missing = MISSING
  create_timestamp: ISO8601timestamp | None | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("archived")
    updator.set_raw("auto_archive_duration")
    updator.set_raw("archive_timestamp")
    updator.set_raw("locked")
    updator.set_raw("invitable")
    updator.set_raw("create_timestamp")

class ThreadMember(DataCacheBase):
  _REPLACE_MAPPING = [
    NormalizedRule("member", "user.id")
  ]
  id: snowflake | Missing = MISSING
  user_id: snowflake | Missing = MISSING
  join_timestamp: ISO8601timestamp
  flags: int
  member: snowflake | Missing = MISSING # guild_member_id (.user.id)
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("id")
    updator.set_raw("user_id")
    updator.set_raw("join_timestamp")
    updator.set_raw("flags")
    updator.set_raw("member")

class DefaultReaction(DataCacheBase):
  emoji_id: snowflake | None
  emoji_name: str | None
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("emoji_id")
    updator.set_raw("emoji_name")

class ForumTag(DataCacheBase):
  id: snowflake
  name: str
  moderated: bool
  emoji_id: snowflake | None
  emoji_name: str | None
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("id")
    updator.set_raw("name")
    updator.set_raw("moderated")
    updator.set_raw("emoji_id")
    updator.set_raw("emoji_name")
## THREAD ##

## CHANNEL ##
class Channel(Thread):
  # add
  threads: list[snowflake]  # thread_id
  join_member_count: int
  def __init__(self) -> None:
    super().__init__()
    self.threads = []
    self.join_member_count = 0
## CHANNEL ##

## STAGE INSTANCE ##
class StageInstance(DataCacheBase):
  id: snowflake
  guild_id: snowflake
  channel_id: snowflake
  topic: str
  privacy_level: int
  discoverable_disabled: bool
  guild_scheduled_event_id: snowflake | None
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("id")
    updator.set_raw("guild_id")
    updator.set_raw("channel_id")
    updator.set_raw("topic")
    updator.set_raw("privacy_level")
    updator.set_raw("discoverable_disabled")
    updator.set_raw("guild_scheduled_event_id")
## STAGE INSTANCE ##

## GUILD SCHEDULED EVENT ##
class GuildScheduledEvent(DataCacheBase):
  _REPLACE_MAPPING = [
    NormalizedRule("creator", "id")
  ]
  id: snowflake
  guild_id: snowflake
  channel_id: snowflake | None
  creator_id: snowflake | None | Missing = MISSING
  name: str
  description: str | None | Missing = MISSING
  scheduled_start_time: ISO8601timestamp
  scheduled_end_time: ISO8601timestamp | None
  privacy_level: int
  status: int
  entity_type: int
  entity_id: snowflake | None
  entity_metadata: GuildScheduledEventEntityMetadata | None
  creator: snowflake | Missing = MISSING  # user_id (.id)
  user_count: int | Missing = MISSING
  image: str | None | Missing = MISSING
  recurrence_rule: GuildScheduledEventRecurrenceRule | None
  # add
  users: list[snowflake]
  def __init__(self) -> None:
    super().__init__()
    self.users = []
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("id")
    updator.set_raw("guild_id")
    updator.set_raw("channel_id")
    updator.set_raw("creator_id")
    updator.set_raw("name")
    updator.set_raw("description")
    updator.set_raw("scheduled_start_time")
    updator.set_raw("scheduled_end_time")
    updator.set_raw("privacy_level")
    updator.set_raw("status")
    updator.set_raw("entity_type")
    updator.set_raw("entity_id")
    updator.set_class("entity_metadata", GuildScheduledEventEntityMetadata)
    updator.set_raw("creator")
    updator.set_raw("user_count")
    updator.set_raw("image")
    updator.set_class("recurrence_rule", GuildScheduledEventRecurrenceRule)

class GuildScheduledEventEntityMetadata(DataCacheBase):
  location: str | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("location")

class GuildScheduledEventRecurrenceRule(DataCacheBase):
  start: ISO8601timestamp
  end: ISO8601timestamp | None
  frequency: int
  interval: int
  by_weekday: list[int] | None
  by_n_weekday: list[int] | None
  by_month: list[int] | None
  by_month_day: list[int] | None
  by_year_day: list[int] | None
  count: int | None
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("start")
    updator.set_raw("end")
    updator.set_raw("frequency")
    updator.set_raw("interval")
    updator.set_list("by_weekday")
    updator.set_list("by_n_weekday")
    updator.set_list("by_month")
    updator.set_list("by_month_day")
    updator.set_list("by_year_day")
    updator.set_raw("count")
## GUILD SCHEDULED EVENT ##

## SOUNDBOARD SOUND ##
class SoundboardSound(DataCacheBase):
  _REPLACE_MAPPING = [
    NormalizedRule("user", "id")
  ]
  name: str
  sound_id: snowflake
  volume: float
  emoji_id: snowflake | None
  emoji_name: str | None
  guild_id: snowflake | Missing = MISSING
  available: bool
  user: snowflake | Missing = MISSING   # user_id (.id)
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("name")
    updator.set_raw("sound_id")
    updator.set_raw("volume")
    updator.set_raw("emoji_id")
    updator.set_raw("emoji_name")
    updator.set_raw("guild_id")
    updator.set_raw("available")
    updator.set_raw("user")
## SOUNDBOARD SOUND ##

## INTEGRATION ##
class Integration(DataCacheBase):
  _REPLACE_MAPPING = [
    NormalizedRule("user", "id")
  ]
  id: snowflake
  name: str
  type: str
  enabled: bool
  syncing: bool | Missing = MISSING
  role_id: snowflake | Missing = MISSING
  enable_emoticons: bool | Missing = MISSING
  expire_behavior: int | Missing = MISSING
  expire_grace_period: int | Missing = MISSING
  user: snowflake | Missing = MISSING   # user_id (.id)
  account: IntegrationAccount
  synced_at: ISO8601timestamp | Missing = MISSING
  subscriber_count: int | Missing = MISSING
  revoked: bool | Missing = MISSING
  application: IntegrationApplication | Missing = MISSING
  scopes: list[str] | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("id")
    updator.set_raw("name")
    updator.set_raw("type")
    updator.set_raw("enabled")
    updator.set_raw("syncing")
    updator.set_raw("role_id")
    updator.set_raw("enable_emoticons")
    updator.set_raw("expire_behavior")
    updator.set_raw("expire_grace_period")
    updator.set_raw("user")
    updator.set_class("account", IntegrationAccount)
    updator.set_raw("synced_at")
    updator.set_raw("subscriber_count")
    updator.set_raw("revoked")
    updator.set_class("application", IntegrationApplication)
    updator.set_list("scopes")

class IntegrationAccount(DataCacheBase):
  id: str
  name: str
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("id")
    updator.set_raw("name")

class IntegrationApplication(DataCacheBase):
  _REPLACE_MAPPING = [
    NormalizedRule("bot", "id")
  ]
  id: snowflake
  name: str
  icon: str | None
  description: str
  bot: snowflake | Missing = MISSING # user_id (.id)
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("id")
    updator.set_raw("name")
    updator.set_raw("icon")
    updator.set_raw("description")
    updator.set_raw("bot")
## INTEGRATION ##

## INVITE ##
class Invite(DataCacheBase):
  _REPLACE_MAPPING = [
    NormalizedRule("inviter", "id")
  ]
  channel_id: snowflake
  code: str
  created_at: ISO8601timestamp
  guild_id: snowflake | Missing = MISSING
  inviter: snowflake | Missing = MISSING  # user_id (.id)
  max_age: int
  max_uses: int
  target_type: int | Missing = MISSING
  target_user: f_user.User | Missing = MISSING
  target_application: Application | Missing = MISSING
  temporary: bool
  uses: int
  expires_at: ISO8601timestamp | None
  role_ids: list[snowflake] | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("channel_id")
    updator.set_raw("code")
    updator.set_raw("created_at")
    updator.set_raw("guild_id")
    updator.set_raw("inviter")
    updator.set_raw("max_age")
    updator.set_raw("max_uses")
    updator.set_raw("target_type")
    updator.set_class("target_user", f_user.User)
    updator.set_class("target_application", Application)
    updator.set_raw("temporary")
    updator.set_raw("uses")
    updator.set_raw("expires_at")
    updator.set_list("role_ids")

class Application(DataCacheBase):
  id: snowflake
  name: str
  icon: str | None
  description: str
  bot_public: bool
  bot_require_code_grant: bool
  verify_key: str
  team: Team | None
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("id")
    updator.set_raw("name")
    updator.set_raw("icon")
    updator.set_raw("description")
    updator.set_raw("bot_public")
    updator.set_raw("bot_require_code_grant")
    updator.set_raw("verify_key")
    updator.set_raw("team")

class Team(DataCacheBase):
  _REPLACE_MAPPING = [
    NormalizedRule("member", "user.id", to_dict=True)
  ]
  icon: str | None
  id: snowflake
  members: dict[snowflake, TeamMember]  # key: user_id (.user.id)
  name: str
  owner_user_id: snowflake
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("icon")
    updator.set_raw("id")
    updator.set_dict_object("members", TeamMember)
    updator.set_raw("name")
    updator.set_raw("owner_user_id")

class TeamMember(DataCacheBase):
  membership_state: int
  team_id: snowflake
  user: f_user.User
  role: str
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("membership_state")
    updator.set_raw("team_id")
    updator.set_class("user", f_user.User)
    updator.set_raw("role")
## INVITE ##

## GUILD ##
class Guild(DataCacheBase):
  _REPLACE_MAPPING = [
    NormalizedRule("roles", "id", to_dict=True),
    NormalizedRule("emojis", "id", to_dict=True),
    NormalizedRule("stickers", "id", to_dict=True),
    NormalizedRule("members", "user.id", to_dict=True),
    NormalizedRule("channels", "id", to_dict=True),
    NormalizedRule("threads", "id", to_dict=True),
    NormalizedRule("stage_instances", "id", to_dict=True),
    NormalizedRule("guild_scheduled_events", "id", to_dict=True),
    NormalizedRule("soundboard_sounds", "sound_id", to_dict=True)
  ]
  id: snowflake
  name: str
  icon: str | None
  icon_hash: str | None | Missing = MISSING
  splash: str | None
  discovery_splash: str | None
  owner: bool | Missing = MISSING
  owner_id: snowflake
  permissions: str | Missing = MISSING
  region: str | None | Missing = MISSING
  afk_channel_id: snowflake | None
  afk_timeout: int
  widget_enabled: bool | Missing = MISSING
  widget_channel_id: snowflake | None | Missing = MISSING
  verification_level: int
  default_message_notifications: int
  explicit_content_filter: int
  roles: dict[snowflake, Role]   # key: role_id(.id)
  emojis: dict[snowflake, Emoji] # key: emoji_id(.id)
  features: list[str]
  mfa_level: int
  application_id: snowflake | None
  system_channel_id: snowflake | None
  system_channel_flags: int
  rules_channel_id: snowflake | None
  max_presences: int | None | Missing = MISSING
  max_members: int | Missing = MISSING
  vanity_url_code: str | None
  description: str | None
  banner: str | None
  premium_tier: int
  premium_subscription_count: int | Missing = MISSING
  preferred_locale: str
  public_updates_channel_id: snowflake | None
  max_video_channel_users: int | Missing = MISSING
  max_stage_video_channel_users: int | Missing = MISSING
  approximate_member_count: int | Missing = MISSING
  approximate_presence_count: int | Missing = MISSING
  welcome_screen: WelcomeScreen | Missing = MISSING
  nsfw_level: int
  stickers: dict[snowflake, Sticker] | Missing = MISSING # key: sticker_id(.id)
  premium_progress_bar_enabled: bool
  safety_alerts_channel_id: snowflake | None
  incidents_data: IncidentsData | None
  # extra fields
  joined_at: ISO8601timestamp
  large: bool
  unavailable: bool | Missing = MISSING
  member_count: int
  members: dict[snowflake, GuildMember] # key: guild_member_id (.user.id)
  channels: dict[snowflake, Channel]    # key: channel_id (.id)
  threads: dict[snowflake, Thread]      # key: thread_id (.id)
  stage_instances: dict[snowflake, StageInstance]               # key: instance_id (.id)
  guild_scheduled_events: dict[snowflake, GuildScheduledEvent]  # key: scheduled_event_id (.id)
  soundboard_sounds: dict[snowflake, SoundboardSound]           # key: sound_id (.sound_id)
  # add
  banned_users: list[snowflake]
  integrations: dict[snowflake, Integration]  # key: integration_id (.id)
  invites: dict[str, Invite]                  # key: invite_code
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("id")
    updator.set_raw("name")
    updator.set_raw("icon")
    updator.set_raw("icon_hash")
    updator.set_raw("splash")
    updator.set_raw("discovery_splash")
    updator.set_raw("owner")
    updator.set_raw("owner_id")
    updator.set_raw("permissions")
    updator.set_raw("region")
    updator.set_raw("afk_channel_id")
    updator.set_raw("afk_timeout")
    updator.set_raw("widget_enabled")
    updator.set_raw("widget_channel_id")
    updator.set_raw("verification_level")
    updator.set_raw("default_message_notifications")
    updator.set_raw("explicit_content_filter")
    updator.set_dict_object("roles", Role)
    updator.set_dict_object("emojis", Emoji)
    updator.set_list("features")
    updator.set_raw("mfa_level")
    updator.set_raw("application_id")
    updator.set_raw("system_channel_id")
    updator.set_raw("system_channel_flags")
    updator.set_raw("rules_channel_id")
    updator.set_raw("max_presences")
    updator.set_raw("max_members")
    updator.set_raw("vanity_url_code")
    updator.set_raw("description")
    updator.set_raw("banner")
    updator.set_raw("premium_tier")
    updator.set_raw("premium_subscription_count")
    updator.set_raw("preferred_locale")
    updator.set_raw("public_updates_channel_id")
    updator.set_raw("max_video_channel_users")
    updator.set_raw("max_stage_video_channel_users")
    updator.set_raw("approximate_member_count")
    updator.set_raw("approximate_presence_count")
    updator.set_class("welcome_screen", WelcomeScreen)
    updator.set_raw("nsfw_level")
    updator.set_dict_object("stickers", Sticker)
    updator.set_raw("premium_progress_bar_enabled")
    updator.set_raw("safety_alerts_channel_id")
    updator.set_class("incidents_data", IncidentsData)
    updator.set_raw("joined_at")
    updator.set_raw("large")
    updator.set_raw("unavailable")
    updator.set_raw("member_count")
    updator.set_dict_object("members", GuildMember)
    updator.set_dict_object("channels", Channel)
    updator.set_dict_object("threads", Thread)
    updator.set_dict_object("stage_instances", StageInstance)
    updator.set_dict_object("guild_scheduled_events", GuildScheduledEvent)
    updator.set_dict_object("soundboard_sounds", SoundboardSound)
## GUILD ##