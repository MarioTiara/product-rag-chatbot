from __future__ import annotations

from app.modules.identity.application.dtos.user_dtos import UserDTO
from app.modules.identity.application.ports.unit_of_work import (
    IdentityUnitOfWork,
)
from app.modules.identity.domain.value_objects.email import Email


class GetUserByEmailUseCase:
    """Retrieve a user by email address."""

    def __init__(self, uow: IdentityUnitOfWork) -> None:
        self._uow = uow

    async def execute(self, email: str) -> UserDTO | None:
        normalized_email = Email(email)
        async with self._uow:
            user = await self._uow.users.get_by_email(normalized_email)

        return UserDTO.from_entity(user) if user is not None else None
