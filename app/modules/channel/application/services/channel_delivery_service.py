from __future__ import annotations

from app.modules.channel.application.dtos.channel_message_dtos import (
    DeliveryRecordDTO,
    RecordIncomingChannelMessageInput,
    RecordOutboundDeliveryInput,
)
from app.modules.channel.application.ports.unit_of_work import ChannelUnitOfWork
from app.modules.channel.application.use_cases.record_incoming_channel_message import (
    RecordIncomingChannelMessageUseCase,
)
from app.modules.channel.application.use_cases.record_outbound_delivery import (
    RecordOutboundDeliveryUseCase,
)


class ChannelDeliveryService:
    """Application service for channel message delivery tracking."""

    def __init__(self, uow: ChannelUnitOfWork) -> None:
        self._incoming = RecordIncomingChannelMessageUseCase(uow)
        self._outbound = RecordOutboundDeliveryUseCase(uow)

    async def record_incoming_message(
        self,
        command: RecordIncomingChannelMessageInput,
    ) -> DeliveryRecordDTO:
        return await self._incoming.execute(command)

    async def record_outbound_delivery(
        self,
        command: RecordOutboundDeliveryInput,
    ) -> DeliveryRecordDTO:
        return await self._outbound.execute(command)
