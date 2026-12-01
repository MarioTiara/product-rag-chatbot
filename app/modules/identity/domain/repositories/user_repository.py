from __future__ import annotations

from abc import ABC, abstractmethod

from app.modules.identity.domain.entities.user import User
from app.modules.identity.domain.value_objects.email import Email
from app.modules.identity.domain.value_objects.user_id import UserId


class UserRepository(ABC):
    """Domain persistence contract for the User aggregate."""

    @abstractmethod
    async def get_by_id(self, user_id: UserId) -> User | None:
        """Retrieve a user aggregate by its unique identifier."""

    @abstractmethod
    async def get_by_email(self, email: Email) -> User | None:
        """Retrieve a user aggregate by normalized email address."""

    @abstractmethod
    async def exists_by_email(self, email: Email) -> bool:
        """Check whether a user with the given email already exists."""

    @abstractmethod
    async def add(self, user: User) -> User:
        """Persist a newly created user aggregate."""

    @abstractmethod
    async def update(self, user: User) -> User:
        """Persist changes to an existing user aggregate."""

    @abstractmethod
    async def delete(self, user_id: UserId) -> None:
        """Remove a user aggregate by its unique identifier."""
