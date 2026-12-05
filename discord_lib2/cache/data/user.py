from __future__ import annotations

from .base import (
  DataCacheBase,
  DataUpdator,
  snowflake,
  Missing,
  MISSING
)
from . import guild as f_guild

class User(DataCacheBase):
  id: snowflake
  username: str
  discriminator: str
  global_name: str | None
  avatar: str | None
  bot: bool | Missing = MISSING
  system: bool | Missing = MISSING
  mfa_enabled: bool | Missing = MISSING
  banner: str | None | Missing = MISSING
  accent_color: int | None | Missing = MISSING
  locale: str | Missing = MISSING
  verified: bool | Missing = MISSING
  email: str | None | Missing = MISSING
  flags: int | Missing = MISSING
  premium_type: int | Missing = MISSING
  public_flags: int | Missing = MISSING
  avatar_decoration_data: f_guild.AvatarDecorationData | None | Missing = MISSING
  collectibles: f_guild.Collectibles | None | Missing = MISSING
  primary_guild: UserPrimaryGuild | None | Missing = MISSING
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("id")
    updator.set_raw("username")
    updator.set_raw("discriminator")
    updator.set_raw("global_name")
    updator.set_raw("avatar")
    updator.set_raw("bot")
    updator.set_raw("system")
    updator.set_raw("mfa_enabled")
    updator.set_raw("banner")
    updator.set_raw("accent_color")
    updator.set_raw("locale")
    updator.set_raw("verified")
    updator.set_raw("email")
    updator.set_raw("flags")
    updator.set_raw("premium_type")
    updator.set_raw("public_flags")
    updator.set_class("avatar_decoration_data", f_guild.AvatarDecorationData)
    updator.set_class("collectibles", f_guild.Collectibles)
    updator.set_class("primary_guild", UserPrimaryGuild)

class UserPrimaryGuild(DataCacheBase):
  identity_guild_id: snowflake | None
  identity_enabled: bool | None
  tag: str | None
  badge: str | None
  def _regist_data(self, updator: DataUpdator):
    updator.set_raw("identity_guild_id")
    updator.set_raw("identity_enabled")
    updator.set_raw("tag")
    updator.set_raw("badge")