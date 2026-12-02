from __future__ import annotations

from types import TracebackType

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.modules.channel.application.ports.unit_of_work import ChannelUnitOfWork
from app.modules.channel.infrastructure.persistence.repositories.sqlalchemy_channel_conversation_repository import (
    SqlAlchemyChannelConversationRepository,
)
from app.modules.channel.infrastructure.persistence.repositories.sqlalchemy_channel_message_repository import (
    SqlAlchemyChannelMessageRepository,
)


class SqlAlchemyChannelUnitOfWork(ChannelUnitOfWork):
    """Async SQLAlchemy Unit of Work for the Channel bounded context."""

    def __init__(
        self,
        *,
        session: AsyncSession | None = None,
        session_factory: async_sessionmaker[AsyncSession] | None = None,
    ) -> None:
        if session is None and session_factory is None:
            raise ValueError(
                "Either session or session_factory must be provided."
            )
        self._external_session = session
        self._session_factory = session_factory
        self._session: AsyncSession | None = None
        self._owns_session = False

    async def __aenter__(self) -> SqlAlchemyChannelUnitOfWork:
        if self._external_session is not None:
            self._session = self._external_session
            self._owns_session = False
        else:
            assert self._session_factory is not None
            self._session = self._session_factory()
            self._owns_session = True

        self.channel_conversations = SqlAlchemyChannelConversationRepository(
            self._session
        )
        self.channel_messages = SqlAlchemyChannelMessageRepository(
            self._session
        )
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if self._session is None:
            return

        try:
            if exc_type is not None:
                await self.rollback()
        finally:
            if self._owns_session:
                await self._session.close()
            self._session = None

    async def commit(self) -> None:
        if self._session is not None:
            await self._session.commit()

    async def rollback(self) -> None:
        if self._session is not None:
            await self._session.rollback()
