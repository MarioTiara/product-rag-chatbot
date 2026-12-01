from __future__ import annotations

from app.modules.identity.application.dtos.user_dtos import UserDTO
from app.modules.identity.application.ports.unit_of_work import (
    IdentityUnitOfWork,
)
from app.modules.identity.domain.value_objects.user_id import UserId


class GetUserByIdUseCase:
    """Retrieve a user by internal identifier."""

    def __init__(self, uow: IdentityUnitOfWork) -> None:
        self._uow = uow

    async def execute(self, user_id: str) -> UserDTO | None:
        uid = UserId(user_id)
        async with self._uow:
            user = await self._uow.users.get_by_id(uid)

        return UserDTO.from_entity(user) if user is not None else None
