from __future__ import annotations

from typing import Protocol

from app.modules.channel.application.exceptions import (
    ConversationUnavailableError,
)
from app.modules.channel.application.ports.conversation_port import (
    ConversationPort,
)


class ConversationFacadeProtocol(Protocol):
    """Structural view of ``conversation/contracts/ConversationFacade``.

    Channel never imports Conversation internals. The composition root passes
    the concrete facade, which must satisfy this protocol.
    """

    async def create_conversation(
        self,
        *,
        user_id: str | None,
        title: str | None,
    ) -> object:
        """Return a conversation DTO exposing an ``id`` attribute."""

    async def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation and its messages."""

    async def is_accessible_by(
        self,
        *,
        conversation_id: str,
        user_id: str | None,
    ) -> bool:
        """Return whether the actor may access the conversation."""


class UnavailableConversationFacade:
    """Placeholder used until the Conversation bounded context is available."""

    def _raise(self) -> None:
        raise ConversationUnavailableError(
            "The Conversation context is not available in this composition."
        )

    async def create_conversation(
        self,
        *,
        user_id: str | None,
        title: str | None,
    ) -> object:
        self._raise()

    async def delete_conversation(self, conversation_id: str) -> bool:
        self._raise()

    async def is_accessible_by(
        self,
        *,
        conversation_id: str,
        user_id: str | None,
    ) -> bool:
        self._raise()


class ConversationFacadeAdapter(ConversationPort):
    """Bridge Channel's outbound port to the Conversation public contract."""

    def __init__(self, facade: ConversationFacadeProtocol) -> None:
        self._facade = facade

    async def create_conversation(
        self,
        *,
        user_id: str | None,
        title: str | None,
    ) -> str:
        conversation = await self._facade.create_conversation(
            user_id=user_id,
            title=title,
        )
        conversation_id = getattr(conversation, "id", None)
        if not conversation_id:
            raise ConversationUnavailableError(
                "Conversation facade returned a DTO without an id."
            )
        return str(conversation_id)

    async def delete_conversation(self, conversation_id: str) -> bool:
        return await self._facade.delete_conversation(conversation_id)

    async def is_accessible_by(
        self,
        *,
        conversation_id: str,
        user_id: str | None,
    ) -> bool:
        return await self._facade.is_accessible_by(
            conversation_id=conversation_id,
            user_id=user_id,
        )
