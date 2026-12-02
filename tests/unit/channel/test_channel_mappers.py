from __future__ import annotations

from datetime import datetime, timezone

from app.modules.channel.domain.enums.channel_message_type import (
    ChannelMessageType,
)
from app.modules.channel.domain.enums.delivery_status import DeliveryStatus
from app.modules.channel.domain.enums.message_direction import MessageDirection
from app.modules.channel.infrastructure.persistence.mappers import (
    channel_conversation_model_to_entity,
    channel_message_model_to_entity,
)
from app.modules.channel.infrastructure.persistence.models.channel_conversation_model import (
    ChannelConversationModel,
)
from app.modules.channel.infrastructure.persistence.models.channel_message_model import (
    ChannelMessageModel,
)
from app.shared.domain.enums.channel_type import ChannelType


def _utc_now() -> datetime:
    return datetime(2026, 1, 1, tzinfo=timezone.utc)


def test_channel_conversation_model_maps_to_entity() -> None:
    model = ChannelConversationModel(
        id=5,
        conversation_id="conv-1",
        channel="telegram",
        channel_chat_id="chat-1",
        channel_thread_id="7",
        created_at=_utc_now(),
    )

    entity = channel_conversation_model_to_entity(model)

    assert entity.id == 5
    assert entity.conversation_id == "conv-1"
    assert entity.channel == ChannelType.TELEGRAM
    assert entity.channel_chat_id == "chat-1"
    assert entity.channel_thread_id == "7"


def test_channel_message_model_maps_to_entity() -> None:
    model = ChannelMessageModel(
        id=9,
        internal_message_id="msg-1",
        channel_conversation_id=5,
        channel_message_id="tg-1",
        message_type="assistant",
        direction="outgoing",
        delivery_status="sent",
        created_at=_utc_now(),
    )

    entity = channel_message_model_to_entity(model)

    assert entity.id == 9
    assert entity.internal_message_id == "msg-1"
    assert entity.channel_conversation_id == 5
    assert entity.channel_message_id == "tg-1"
    assert entity.message_type == ChannelMessageType.ASSISTANT
    assert entity.direction == MessageDirection.OUTGOING
    assert entity.delivery_status == DeliveryStatus.SENT
