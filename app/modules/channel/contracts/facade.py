from app.modules.channel.application.dtos import (
    ChannelConversationDTO,
    ClearChannelConversationInput,
    DeliveryRecordDTO,
    RecordIncomingChannelMessageInput,
    RecordOutboundDeliveryInput,
    ResolveChannelConversationInput,
)
from app.modules.channel.application.services.channel_delivery_service import (
    ChannelDeliveryService,
)
from app.modules.channel.application.services.channel_routing_service import (
    ChannelRoutingService,
)


class ChannelFacade:
    """Public module entry point for the Channel bounded context."""

    def __init__(
        self,
        *,
        routing_service: ChannelRoutingService,
        delivery_service: ChannelDeliveryService,
    ) -> None:
        self._routing = routing_service
        self._delivery = delivery_service

    async def resolve_channel_conversation(
        self,
        command: ResolveChannelConversationInput,
    ) -> ChannelConversationDTO:
        return await self._routing.resolve_channel_conversation(command)

    async def clear_channel_conversation(
        self,
        command: ClearChannelConversationInput,
    ) -> None:
        await self._routing.clear_channel_conversation(command)

    async def record_incoming_message(
        self,
        command: RecordIncomingChannelMessageInput,
    ) -> DeliveryRecordDTO:
        return await self._delivery.record_incoming_message(command)

    async def record_outbound_delivery(
        self,
        command: RecordOutboundDeliveryInput,
    ) -> DeliveryRecordDTO:
        return await self._delivery.record_outbound_delivery(command)
