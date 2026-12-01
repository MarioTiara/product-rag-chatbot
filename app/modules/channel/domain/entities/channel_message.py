from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field
from __future__ import annotations

from app.modules.channel.domain.enums.channel_message_type import ChannelMessageType
from app.modules.channel.domain.enums.delivery_status import DeliveryStatus
from app.modules.channel.domain.enums.message_direction import MessageDirection


class ChannelMessage(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: UUID = Field(default_factory=uuid4)

    internal_message_id: str
    channel_conversation_id: int

    channel_message_id: str

    direction : MessageDirection
    message_type: ChannelMessageType

    delivery_status: DeliveryStatus = DeliveryStatus.PENDING

    created_at: datetime | None = None
    
    def mark_as_sent(self, channel_message_id: str) -> ChannelMessage:
        if self.direction != MessageDirection.OUTGOING:
            raise ValueError("Only outgoing messages can be marked as sent.")

        if self.delivery_status != DeliveryStatus.PENDING:
            raise ValueError("Only pending messages can be marked as sent.")

        if not channel_message_id:
            raise ValueError("Channel message ID cannot be empty.")

        return self.model_copy(
            update={
                "channel_message_id": channel_message_id,
                "delivery_status": DeliveryStatus.SENT,
            }
        )

    def mark_as_delivered(self) -> ChannelMessage:
        if self.delivery_status != DeliveryStatus.SENT:
            raise ValueError("Only sent messages can be marked as delivered.")

        return self.model_copy(
            update={"delivery_status": DeliveryStatus.DELIVERED}
        )

    def mark_as_read(self) -> ChannelMessage:
        if self.delivery_status != DeliveryStatus.DELIVERED:
            raise ValueError("Only delivered messages can be marked as read.")

        return self.model_copy(
            update={"delivery_status": DeliveryStatus.READ}
        )

    def mark_as_failed(self) -> ChannelMessage:
        if self.direction != MessageDirection.OUTGOING:
            raise ValueError("Only outgoing messages can be marked as failed.")

        if self.delivery_status not in (
            DeliveryStatus.PENDING,
            DeliveryStatus.SENT,
        ):
            raise ValueError("Message cannot be marked as failed.")

        return self.model_copy(
            update={"delivery_status": DeliveryStatus.FAILED}
        )

    @property
    def is_delivered(self) -> bool:
        return self.delivery_status in (
            DeliveryStatus.DELIVERED,
            DeliveryStatus.READ,
        )

    @property
    def is_failed(self) -> bool:
        return self.delivery_status == DeliveryStatus.FAILED

    @property
    def is_read(self) -> bool:
        return self.delivery_status == DeliveryStatus.READ