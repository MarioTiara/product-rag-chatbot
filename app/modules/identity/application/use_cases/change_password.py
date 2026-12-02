from __future__ import annotations

from app.modules.identity.application.dtos.password_dtos import (
    ChangePasswordInput,
)
from app.modules.identity.application.dtos.user_dtos import UserDTO
from app.modules.identity.application.exceptions import (
    InvalidCurrentPasswordError,
    InvalidPasswordError,
)
from app.modules.identity.application.ports.password_hasher import (
    PasswordHasher,
)
from app.modules.identity.application.ports.unit_of_work import (
    IdentityUnitOfWork,
)
from app.modules.identity.domain.exceptions import (
    InactiveUserError,
    InvalidPasswordHashError,
    UserNotFoundError,
)
from app.modules.identity.domain.value_objects.password_hash import PasswordHash
from app.modules.identity.domain.value_objects.user_id import UserId


class ChangePasswordUseCase:
    """Verify the current password and replace it with a newly hashed password."""

    def __init__(
        self,
        uow: IdentityUnitOfWork,
        password_hasher: PasswordHasher,
    ) -> None:
        self._uow = uow
        self._password_hasher = password_hasher

    async def execute(self, command: ChangePasswordInput) -> UserDTO:
        if not isinstance(command.new_password, str) or not command.new_password.strip():
            raise InvalidPasswordError("New password cannot be empty.")

        user_id = UserId(command.user_id)

        async with self._uow:
            user = await self._uow.users.get_by_id(user_id)
            if user is None:
                raise UserNotFoundError(f"User '{user_id.value}' not found.")

            try:
                stored_hash = user.ensure_can_authenticate()
            except (InactiveUserError, InvalidPasswordHashError) as exc:
                raise InvalidCurrentPasswordError(
                    "Current password is incorrect."
                ) from exc

            if not self._password_hasher.verify(
                command.current_password,
                stored_hash.value,
            ):
                raise InvalidCurrentPasswordError(
                    "Current password is incorrect."
                )

            user.change_password_hash(
                PasswordHash(self._password_hasher.hash(command.new_password))
            )

            updated = await self._uow.users.update(user)
            await self._uow.commit()

        return UserDTO.from_entity(updated)
