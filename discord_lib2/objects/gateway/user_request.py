from discord_lib2.network.gateway.event_controller import EventGatewayController

from discord_lib2.objects.gateway import request_payload

snowflake = str

class GatewayRequest:
  def __init__(self, event_controller: EventGatewayController) -> None:
    self.__gateway = event_controller

  async def request_guild_member(self, payload: request_payload.RequestGuildMembers) -> None:
    await self.__gateway.send(payload.get())

  async def request_soundboard_sounds(self, payload: request_payload.RequestSoundboardSounds) -> None:
    await self.__gateway.send(payload.get())

  async def request_channel_info(self, payload: request_payload.RequestChannelInfo) -> None:
    await self.__gateway.send(payload.get())