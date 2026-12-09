from discord_lib2.network.gateway.event_gateway import EventGateway

from discord_lib2.objects.gateway import request_payload

snowflake = str

class GatewayRequest:
  def __init__(self, ws_event_gateway: EventGateway) -> None:
    self.__gateway = ws_event_gateway

  async def request_guild_member(self, payload: request_payload.RequestGuildMembers) -> None:
    await self.__gateway.send_data(payload.get())

  async def request_soundboard_sounds(self, payload: request_payload.RequestSoundboardSounds) -> None:
    await self.__gateway.send_data(payload.get())

  async def request_channel_info(self, payload: request_payload.RequestChannelInfo) -> None:
    await self.__gateway.send_data(payload.get())