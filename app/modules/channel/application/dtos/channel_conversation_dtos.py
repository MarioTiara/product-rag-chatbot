from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.modules.channel.domain.entities.channel_conversation import (
    ChannelConversation,
)
from app.shared.domain.enums.channel_type import ChannelType


class ChannelConversationDTO(BaseModel):
    """External representation of a channel conversation binding."""

    model_config = ConfigDict(frozen=True)

    id: int | None = None
    conversation_id: str
    channel: ChannelType
    channel_chat_id: str
    channel_thread_id: str
    created_at: datetime

    @classmethod
    def from_entity(
        cls,
        channel_conversation: ChannelConversation,
    ) -> ChannelConversationDTO:
        return cls(
            id=channel_conversation.id,
            conversation_id=channel_conversation.conversation_id,
            channel=channel_conversation.channel,
            channel_chat_id=channel_conversation.channel_chat_id,
            channel_thread_id=channel_conversation.channel_thread_id,
            created_at=channel_conversation.created_at,
        )


class ResolveChannelConversationInput(BaseModel):
    """Input DTO for resolving or creating a channel conversation binding."""

    model_config = ConfigDict(frozen=True)

    channel: ChannelType
    channel_chat_id: str
    channel_thread_id: str = ""
    conversation_title: str | None = None
    user_id: str | None = None


class ClearChannelConversationInput(BaseModel):
    """Input DTO for clearing a channel conversation binding."""

    model_config = ConfigDict(frozen=True)

    channel: ChannelType
    channel_chat_id: str
    channel_thread_id: str = ""
    actor_user_id: str | None = None
