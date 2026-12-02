from __future__ import annotations

from abc import ABC, abstractmethod

from app.modules.channel.domain.entities.channel_message import ChannelMessage


class ChannelMessageRepository(ABC):
    """Domain persistence contract for the ChannelMessage aggregate."""

    @abstractmethod
    async def get_by_id(self, channel_message_id: int) -> ChannelMessage | None:
        """Retrieve a channel message by its internal ID."""

    @abstractmethod
    async def get_by_external_message(
        self,
        *,
        channel_conversation_id: int,
        channel_message_id: str,
    ) -> ChannelMessage | None:
        """Retrieve a channel message by its external message ID."""

    @abstractmethod
    async def list_by_conversation(
        self,
        channel_conversation_id: int,
        *,
        limit: int = 100,
    ) -> list[ChannelMessage]:
        """List the most recent channel messages for a channel conversation."""

    @abstractmethod
    async def list_by_internal_message(
        self,
        internal_message_id: str,
    ) -> list[ChannelMessage]:
        """List channel delivery records for an internal message."""

    @abstractmethod
    async def add(self, channel_message: ChannelMessage) -> ChannelMessage:
        """Persist a new channel message delivery record."""

    @abstractmethod
    async def update(self, channel_message: ChannelMessage) -> ChannelMessage:
        """Persist changes to an existing channel message delivery record."""
