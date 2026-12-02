from __future__ import annotations

from abc import ABC, abstractmethod
from types import TracebackType

from app.modules.channel.domain.repositories.channel_conversation_repository import (
    ChannelConversationRepository,
)
from app.modules.channel.domain.repositories.channel_message_repository import (
    ChannelMessageRepository,
)


class ChannelUnitOfWork(ABC):
    """Transactional boundary exposing Channel repositories."""

    channel_conversations: ChannelConversationRepository
    channel_messages: ChannelMessageRepository

    @abstractmethod
    async def __aenter__(self) -> ChannelUnitOfWork:
        """Enter the transactional context."""

    @abstractmethod
    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Exit the transactional context, rolling back on unhandled errors."""

    @abstractmethod
    async def commit(self) -> None:
        """Commit pending changes in the current transaction."""

    @abstractmethod
    async def rollback(self) -> None:
        """Roll back pending changes in the current transaction."""
