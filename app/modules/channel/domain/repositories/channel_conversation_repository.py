from __future__ import annotations

from abc import ABC, abstractmethod

from app.modules.channel.domain.entities.channel_conversation import (
    ChannelConversation,
)
from app.modules.channel.domain.value_objects.external_chat_ref import (
    ExternalChatRef,
)


class ChannelConversationRepository(ABC):
    """Domain persistence contract for the ChannelConversation aggregate."""

    @abstractmethod
    async def get_by_id(
        self,
        channel_conversation_id: int,
    ) -> ChannelConversation | None:
        """Retrieve a channel conversation by its internal ID."""

    @abstractmethod
    async def get_by_external_ref(
        self,
        external_ref: ExternalChatRef,
    ) -> ChannelConversation | None:
        """Retrieve the binding for an external chat/thread."""

    @abstractmethod
    async def list_by_conversation(
        self,
        conversation_id: str,
    ) -> list[ChannelConversation]:
        """List all channel bindings that reference an internal conversation."""

    @abstractmethod
    async def add(
        self,
        channel_conversation: ChannelConversation,
    ) -> ChannelConversation:
        """Persist a new channel conversation binding."""

    @abstractmethod
    async def delete(self, channel_conversation_id: int) -> None:
        """Delete a channel conversation binding by its internal ID."""
