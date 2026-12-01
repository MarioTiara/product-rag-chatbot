from __future__ import annotations

from types import TracebackType

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.modules.identity.application.ports.unit_of_work import (
    IdentityUnitOfWork,
)
from app.modules.identity.infrastructure.persistence.repositories.sqlalchemy_channel_identity_repository import (
    SqlAlchemyChannelIdentityRepository,
)
from app.modules.identity.infrastructure.persistence.repositories.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)


class SqlAlchemyIdentityUnitOfWork(IdentityUnitOfWork):
    """Async SQLAlchemy Unit of Work for the Identity bounded context."""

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

    async def __aenter__(self) -> SqlAlchemyIdentityUnitOfWork:
        if self._external_session is not None:
            self._session = self._external_session
            self._owns_session = False
        else:
            assert self._session_factory is not None
            self._session = self._session_factory()
            self._owns_session = True

        self.users = SqlAlchemyUserRepository(self._session)
        self.channel_identities = SqlAlchemyChannelIdentityRepository(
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
