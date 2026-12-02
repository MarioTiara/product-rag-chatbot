from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, timezone

from app.modules.channel.domain.enums.channel_message_type import (
    ChannelMessageType,
)
from app.modules.channel.domain.enums.delivery_status import DeliveryStatus
from app.modules.channel.domain.enums.message_direction import MessageDirection
from app.modules.channel.domain.exceptions import (
    DuplicateChannelMessageError,
    InvalidChannelMessageIdError,
    InvalidDeliveryTransitionError,
)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _normalize_channel_message_id(channel_message_id: str) -> str:
    if not isinstance(channel_message_id, str):
        raise InvalidChannelMessageIdError(
            "Channel message ID must be a string."
        )

    normalized = channel_message_id.strip()
    if not normalized:
        raise InvalidChannelMessageIdError(
            "Channel message ID cannot be empty."
        )

    if len(normalized) > 255:
        raise InvalidChannelMessageIdError(
            "Channel message ID cannot exceed 255 characters."
        )

    return normalized


@dataclass(frozen=True, slots=True)
class ChannelMessage:
    """Aggregate root tracking delivery of one internal message on a channel."""

    id: int | None
    internal_message_id: str
    channel_conversation_id: int
    channel_message_id: str | None
    message_type: ChannelMessageType
    direction: MessageDirection
    delivery_status: DeliveryStatus
    created_at: datetime

    def __post_init__(self) -> None:
        if not isinstance(self.internal_message_id, str) or not self.internal_message_id.strip():
            raise InvalidChannelMessageIdError(
                "Internal message ID cannot be empty."
            )

        if not isinstance(self.channel_conversation_id, int) or self.channel_conversation_id < 1:
            raise InvalidChannelMessageIdError(
                "Channel conversation ID must be a positive integer."
            )

        if self.channel_message_id is not None:
            object.__setattr__(
                self,
                "channel_message_id",
                _normalize_channel_message_id(self.channel_message_id),
            )

    @classmethod
    def record_incoming(
        cls,
        *,
        internal_message_id: str,
        channel_conversation_id: int,
        channel_message_id: str,
        message_type: ChannelMessageType = ChannelMessageType.USER,
        created_at: datetime | None = None,
        channel_message_pk: int | None = None,
    ) -> ChannelMessage:
        """Record an inbound external message already received by the platform."""
        return cls(
            id=channel_message_pk,
            internal_message_id=internal_message_id.strip(),
            channel_conversation_id=channel_conversation_id,
            channel_message_id=_normalize_channel_message_id(channel_message_id),
            message_type=message_type,
            direction=MessageDirection.INCOMING,
            delivery_status=DeliveryStatus.RECEIVED,
            created_at=created_at or _utc_now(),
        )

    @classmethod
    def record_outgoing(
        cls,
        *,
        internal_message_id: str,
        channel_conversation_id: int,
        channel_message_id: str | None = None,
        message_type: ChannelMessageType = ChannelMessageType.ASSISTANT,
        delivery_status: DeliveryStatus = DeliveryStatus.PENDING,
        created_at: datetime | None = None,
        channel_message_pk: int | None = None,
    ) -> ChannelMessage:
        """Record an outbound message awaiting an external channel message id."""
        if delivery_status == DeliveryStatus.SENT and channel_message_id is None:
            raise InvalidChannelMessageIdError(
                "Sent messages require a channel message ID."
            )

        if delivery_status not in (
            DeliveryStatus.PENDING,
            DeliveryStatus.SENT,
            DeliveryStatus.FAILED,
        ):
            raise InvalidDeliveryTransitionError(
                "Outbound messages must start as pending, sent, or failed."
            )

        return cls(
            id=channel_message_pk,
            internal_message_id=internal_message_id.strip(),
            channel_conversation_id=channel_conversation_id,
            channel_message_id=(
                _normalize_channel_message_id(channel_message_id)
                if channel_message_id is not None
                else None
            ),
            message_type=message_type,
            direction=MessageDirection.OUTGOING,
            delivery_status=delivery_status,
            created_at=created_at or _utc_now(),
        )

    def mark_as_sent(self, channel_message_id: str) -> ChannelMessage:
        """Attach the external message id and transition PENDING -> SENT."""
        if self.direction != MessageDirection.OUTGOING:
            raise InvalidDeliveryTransitionError(
                "Only outgoing messages can be marked as sent."
            )

        if self.delivery_status != DeliveryStatus.PENDING:
            raise InvalidDeliveryTransitionError(
                "Only pending messages can be marked as sent."
            )

        normalized = _normalize_channel_message_id(channel_message_id)
        if self.channel_message_id is not None and self.channel_message_id != normalized:
            raise DuplicateChannelMessageError(
                "Message already has a different channel message ID."
            )

        return replace(
            self,
            channel_message_id=normalized,
            delivery_status=DeliveryStatus.SENT,
        )

    def mark_as_delivered(self) -> ChannelMessage:
        """Transition SENT -> DELIVERED."""
        if self.delivery_status != DeliveryStatus.SENT:
            raise InvalidDeliveryTransitionError(
                "Only sent messages can be marked as delivered."
            )

        return replace(self, delivery_status=DeliveryStatus.DELIVERED)

    def mark_as_read(self) -> ChannelMessage:
        """Transition DELIVERED -> READ."""
        if self.delivery_status != DeliveryStatus.DELIVERED:
            raise InvalidDeliveryTransitionError(
                "Only delivered messages can be marked as read."
            )

        return replace(self, delivery_status=DeliveryStatus.READ)

    def mark_as_failed(self) -> ChannelMessage:
        """Transition PENDING or SENT -> FAILED."""
        if self.direction != MessageDirection.OUTGOING:
            raise InvalidDeliveryTransitionError(
                "Only outgoing messages can be marked as failed."
            )

        if self.delivery_status not in (
            DeliveryStatus.PENDING,
            DeliveryStatus.SENT,
        ):
            raise InvalidDeliveryTransitionError(
                "Message cannot be marked as failed."
            )

        return replace(self, delivery_status=DeliveryStatus.FAILED)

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
