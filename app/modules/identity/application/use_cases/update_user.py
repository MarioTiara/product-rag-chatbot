from __future__ import annotations

from app.modules.identity.application.dtos.user_dtos import (
    UpdateUserInput,
    UserDTO,
)
from app.modules.identity.application.ports.unit_of_work import (
    IdentityUnitOfWork,
)
from app.modules.identity.domain.exceptions import (
    DuplicateEmailError,
    UserNotFoundError,
)
from app.modules.identity.domain.value_objects.email import Email
from app.modules.identity.domain.value_objects.user_id import UserId


class UpdateUserUseCase:
    """Update user profile attributes while preserving email uniqueness."""

    def __init__(self, uow: IdentityUnitOfWork) -> None:
        self._uow = uow

    async def execute(self, command: UpdateUserInput) -> UserDTO:
        user_id = UserId(command.user_id)

        async with self._uow:
            user = await self._uow.users.get_by_id(user_id)
            if user is None:
                raise UserNotFoundError(f"User '{user_id.value}' not found.")

            if command.update_email:
                new_email = (
                    Email(command.email) if command.email is not None else None
                )
                if new_email is not None and new_email != user.email:
                    if await self._uow.users.exists_by_email(new_email):
                        raise DuplicateEmailError("Email is already registered.")
                user.change_email(new_email)

            if command.update_display_name:
                user.change_display_name(command.display_name)

            updated = await self._uow.users.update(user)
            await self._uow.commit()

        return UserDTO.from_entity(updated)
