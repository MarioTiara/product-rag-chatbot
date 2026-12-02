from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.modules.channel.domain.entities.channel_message import ChannelMessage
from app.modules.channel.domain.enums.channel_message_type import (
    ChannelMessageType,
)
from app.modules.channel.domain.enums.delivery_status import DeliveryStatus
from app.modules.channel.domain.enums.message_direction import MessageDirection


class DeliveryRecordDTO(BaseModel):
    """External representation of a channel message delivery record."""

    model_config = ConfigDict(frozen=True)

    id: int | None = None
    internal_message_id: str
    channel_conversation_id: int
    channel_message_id: str | None = None
    message_type: ChannelMessageType
    direction: MessageDirection
    delivery_status: DeliveryStatus
    created_at: datetime

    @classmethod
    def from_entity(cls, message: ChannelMessage) -> DeliveryRecordDTO:
        return cls(
            id=message.id,
            internal_message_id=message.internal_message_id,
            channel_conversation_id=message.channel_conversation_id,
            channel_message_id=message.channel_message_id,
            message_type=message.message_type,
            direction=message.direction,
            delivery_status=message.delivery_status,
            created_at=message.created_at,
        )


class RecordIncomingChannelMessageInput(BaseModel):
    """Input DTO for recording an inbound external message mapping."""

    model_config = ConfigDict(frozen=True)

    internal_message_id: str
    channel_conversation_id: int
    channel_message_id: str
    message_type: ChannelMessageType = ChannelMessageType.USER


class RecordOutboundDeliveryInput(BaseModel):
    """Input DTO for recording an outbound message delivery outcome."""

    model_config = ConfigDict(frozen=True)

    internal_message_id: str
    channel_conversation_id: int
    channel_message_id: str
    delivery_status: DeliveryStatus
    message_type: ChannelMessageType = ChannelMessageType.ASSISTANT
