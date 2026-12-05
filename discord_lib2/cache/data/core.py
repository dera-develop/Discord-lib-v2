from . import guild, user
from .base import(
  snowflake
)
from discord_lib2.objects.gateway.recv_event_object import Application
from discord_lib2.objects.types import *

from typing import Any

class Data:
  def __init__(self) -> None:
    self.users: dict[snowflake, user.User] = {}
    self.guilds: dict[snowflake, guild.Guild] = {}
    self.application: Application = Application(snowflake(""), "", "", False, False, "")

class DataCacheVault:
  def __init__(self) -> None:
    self.data: Data = Data()
    self.additional: Any = {}