from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from app.modules.channel.domain.exceptions import (
    InvalidChannelConversationIdError,
)
from app.modules.channel.domain.value_objects.external_chat_ref import (
    ExternalChatRef,
)
from app.shared.domain.enums.channel_type import ChannelType


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(slots=True)
class ChannelConversation:
    """Aggregate root binding an external chat/thread to an internal conversation."""

    id: int | None
    conversation_id: str
    channel: ChannelType
    channel_chat_id: str
    channel_thread_id: str
    created_at: datetime

    def __post_init__(self) -> None:
        if not isinstance(self.conversation_id, str) or not self.conversation_id.strip():
            raise InvalidChannelConversationIdError(
                "Conversation ID cannot be empty."
            )

        ref = ExternalChatRef(
            channel=self.channel,
            channel_chat_id=self.channel_chat_id,
            channel_thread_id=self.channel_thread_id,
        )
        self.conversation_id = self.conversation_id.strip()
        self.channel = ref.channel
        self.channel_chat_id = ref.channel_chat_id
        self.channel_thread_id = ref.channel_thread_id

    @classmethod
    def bind(
        cls,
        *,
        conversation_id: str,
        external_ref: ExternalChatRef,
        channel_conversation_id: int | None = None,
        created_at: datetime | None = None,
    ) -> ChannelConversation:
        """Create a new binding between an external chat and a conversation."""
        return cls(
            id=channel_conversation_id,
            conversation_id=conversation_id,
            channel=external_ref.channel,
            channel_chat_id=external_ref.channel_chat_id,
            channel_thread_id=external_ref.channel_thread_id,
            created_at=created_at or _utc_now(),
        )

    @property
    def external_ref(self) -> ExternalChatRef:
        return ExternalChatRef(
            channel=self.channel,
            channel_chat_id=self.channel_chat_id,
            channel_thread_id=self.channel_thread_id,
        )

    def belongs_to_channel(self, channel: ChannelType) -> bool:
        return self.channel == channel

    def references_conversation(self, conversation_id: str) -> bool:
        return self.conversation_id == conversation_id
