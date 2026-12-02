from __future__ import annotations

from datetime import timezone

from app.modules.channel.domain.entities.channel_conversation import (
    ChannelConversation,
)
from app.modules.channel.domain.entities.channel_message import ChannelMessage
from app.modules.channel.domain.enums.channel_message_type import (
    ChannelMessageType,
)
from app.modules.channel.domain.enums.delivery_status import DeliveryStatus
from app.modules.channel.domain.enums.message_direction import MessageDirection
from app.modules.channel.infrastructure.persistence.models.channel_conversation_model import (
    ChannelConversationModel,
)
from app.modules.channel.infrastructure.persistence.models.channel_message_model import (
    ChannelMessageModel,
)
from app.shared.domain.enums.channel_type import ChannelType


def _ensure_utc(dt):
    if dt is not None and dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def channel_conversation_model_to_entity(
    model: ChannelConversationModel,
) -> ChannelConversation:
    """Map a SQLAlchemy ChannelConversationModel row to a domain entity."""
    return ChannelConversation(
        id=model.id,
        conversation_id=model.conversation_id,
        channel=ChannelType(model.channel),
        channel_chat_id=model.channel_chat_id,
        channel_thread_id=model.channel_thread_id or "",
        created_at=_ensure_utc(model.created_at),
    )


def channel_conversation_entity_to_model(
    entity: ChannelConversation,
) -> ChannelConversationModel:
    """Map a ChannelConversation entity to a new SQLAlchemy model."""
    return ChannelConversationModel(
        conversation_id=entity.conversation_id,
        channel=entity.channel.value,
        channel_chat_id=entity.channel_chat_id,
        channel_thread_id=entity.channel_thread_id,
        created_at=entity.created_at,
    )


def channel_message_model_to_entity(
    model: ChannelMessageModel,
) -> ChannelMessage:
    """Map a SQLAlchemy ChannelMessageModel row to a domain entity."""
    return ChannelMessage(
        id=model.id,
        internal_message_id=model.internal_message_id,
        channel_conversation_id=model.channel_conversation_id,
        channel_message_id=model.channel_message_id,
        message_type=ChannelMessageType(model.message_type),
        direction=MessageDirection(model.direction),
        delivery_status=DeliveryStatus(model.delivery_status),
        created_at=_ensure_utc(model.created_at),
    )


def channel_message_entity_to_model(
    entity: ChannelMessage,
) -> ChannelMessageModel:
    """Map a ChannelMessage entity to a new SQLAlchemy model."""
    return ChannelMessageModel(
        internal_message_id=entity.internal_message_id,
        channel_conversation_id=entity.channel_conversation_id,
        channel_message_id=entity.channel_message_id,
        message_type=entity.message_type.value,
        direction=entity.direction.value,
        delivery_status=entity.delivery_status.value,
        created_at=entity.created_at,
    )
