from __future__ import annotations

from app.modules.identity.application.ports.unit_of_work import (
    IdentityUnitOfWork,
)
from app.modules.identity.domain.value_objects.user_id import UserId


class DeleteUserUseCase:
    """Delete a user account by ID."""

    def __init__(self, uow: IdentityUnitOfWork) -> None:
        self._uow = uow

    async def execute(self, user_id: str) -> None:
        uid = UserId(user_id)
        async with self._uow:
            await self._uow.users.delete(uid)
            await self._uow.commit()
