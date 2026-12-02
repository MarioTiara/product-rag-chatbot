from __future__ import annotations

from datetime import datetime, timezone

from app.modules.channel.domain.entities.channel_conversation import (
    ChannelConversation,
)
from app.modules.channel.domain.entities.channel_message import ChannelMessage
from app.modules.channel.domain.enums.channel_message_type import (
    ChannelMessageType,
)
from app.modules.channel.domain.enums.delivery_status import DeliveryStatus
from app.modules.channel.domain.enums.message_direction import MessageDirection
from app.modules.channel.domain.exceptions import (
    InvalidChannelChatIdError,
    InvalidChannelMessageIdError,
    InvalidDeliveryTransitionError,
)
from app.modules.channel.domain.value_objects.external_chat_ref import (
    ExternalChatRef,
)
from app.shared.domain.enums.channel_type import ChannelType


def utc_now() -> datetime:
    return datetime(2026, 1, 1, tzinfo=timezone.utc)


def test_external_chat_ref_normalizes_and_validates() -> None:
    ref = ExternalChatRef(
        channel=ChannelType.TELEGRAM,
        channel_chat_id="  chat-1  ",
        channel_thread_id="  7 ",
    )
    assert ref.channel_chat_id == "chat-1"
    assert ref.channel_thread_id == "7"

    try:
        ExternalChatRef(channel=ChannelType.WEB, channel_chat_id="   ")
    except InvalidChannelChatIdError:
        pass
    else:  # pragma: no cover - explicit failure
        raise AssertionError("blank chat id must be rejected")


def test_channel_conversation_bind_uses_external_ref() -> None:
    binding = ChannelConversation.bind(
        conversation_id="conv-1",
        external_ref=ExternalChatRef(
            channel=ChannelType.TELEGRAM,
            channel_chat_id="chat-1",
        ),
        created_at=utc_now(),
    )

    assert binding.id is None
    assert binding.channel == ChannelType.TELEGRAM
    assert binding.channel_thread_id == ""
    assert binding.references_conversation("conv-1")
    assert binding.belongs_to_channel(ChannelType.TELEGRAM)


def test_incoming_message_starts_received() -> None:
    message = ChannelMessage.record_incoming(
        internal_message_id="msg-1",
        channel_conversation_id=1,
        channel_message_id="tg-1",
        created_at=utc_now(),
    )

    assert message.direction == MessageDirection.INCOMING
    assert message.delivery_status == DeliveryStatus.RECEIVED
    assert message.message_type == ChannelMessageType.USER


def test_outgoing_delivery_state_machine() -> None:
    message = ChannelMessage.record_outgoing(
        internal_message_id="msg-1",
        channel_conversation_id=1,
        created_at=utc_now(),
    )
    assert message.delivery_status == DeliveryStatus.PENDING
    assert message.channel_message_id is None

    sent = message.mark_as_sent("tg-42")
    assert sent.delivery_status == DeliveryStatus.SENT
    assert sent.channel_message_id == "tg-42"

    delivered = sent.mark_as_delivered()
    assert delivered.delivery_status == DeliveryStatus.DELIVERED
    assert delivered.is_delivered

    read = delivered.mark_as_read()
    assert read.delivery_status == DeliveryStatus.READ
    assert read.is_read


def test_outgoing_message_can_fail_only_from_pending_or_sent() -> None:
    message = ChannelMessage.record_outgoing(
        internal_message_id="msg-1",
        channel_conversation_id=1,
        created_at=utc_now(),
    )
    assert message.mark_as_failed().is_failed

    delivered = message.mark_as_sent("tg-1").mark_as_delivered()
    try:
        delivered.mark_as_failed()
    except InvalidDeliveryTransitionError:
        pass
    else:  # pragma: no cover - explicit failure
        raise AssertionError("delivered messages cannot fail")


def test_incoming_message_cannot_be_marked_sent() -> None:
    message = ChannelMessage.record_incoming(
        internal_message_id="msg-1",
        channel_conversation_id=1,
        channel_message_id="tg-1",
        created_at=utc_now(),
    )
    try:
        message.mark_as_sent("tg-2")
    except InvalidDeliveryTransitionError:
        pass
    else:  # pragma: no cover - explicit failure
        raise AssertionError("incoming messages cannot be sent")


def test_channel_message_rejects_blank_external_id() -> None:
    try:
        ChannelMessage.record_incoming(
            internal_message_id="msg-1",
            channel_conversation_id=1,
            channel_message_id="   ",
            created_at=utc_now(),
        )
    except InvalidChannelMessageIdError:
        pass
    else:  # pragma: no cover - explicit failure
        raise AssertionError("blank channel message id must be rejected")
