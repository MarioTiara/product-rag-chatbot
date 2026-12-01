from __future__ import annotations

from abc import ABC, abstractmethod
from types import TracebackType

from app.modules.identity.domain.repositories.channel_identity_repository import (
    ChannelIdentityRepository,
)
from app.modules.identity.domain.repositories.user_repository import (
    UserRepository,
)


class IdentityUnitOfWork(ABC):
    """Transactional boundary exposing Identity repositories."""

    users: UserRepository
    channel_identities: ChannelIdentityRepository

    @abstractmethod
    async def __aenter__(self) -> IdentityUnitOfWork:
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
