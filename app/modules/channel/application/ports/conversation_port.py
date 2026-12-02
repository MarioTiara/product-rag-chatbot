from __future__ import annotations

from abc import ABC, abstractmethod


class ConversationPort(ABC):
    """Outbound port for the Conversation bounded context.

    Channel never imports Conversation internals. The composition root supplies
    an adapter backed by ``conversation/contracts/ConversationFacade``.
    """

    @abstractmethod
    async def create_conversation(
        self,
        *,
        user_id: str | None,
        title: str | None,
    ) -> str:
        """Create a conversation and return its identifier."""

    @abstractmethod
    async def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation and its messages, returning whether it existed."""

    @abstractmethod
    async def is_accessible_by(
        self,
        *,
        conversation_id: str,
        user_id: str | None,
    ) -> bool:
        """Return whether the actor may clear the referenced conversation."""
