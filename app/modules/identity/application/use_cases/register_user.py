from __future__ import annotations

from app.modules.identity.application.dtos.auth_dtos import RegisterUserInput
from app.modules.identity.application.dtos.user_dtos import UserDTO
from app.modules.identity.application.exceptions import InvalidPasswordError
from app.modules.identity.application.ports.password_hasher import (
    PasswordHasher,
)
from app.modules.identity.application.ports.unit_of_work import (
    IdentityUnitOfWork,
)
from app.modules.identity.domain.entities.user import User
from app.modules.identity.domain.exceptions import DuplicateEmailError
from app.modules.identity.domain.value_objects.email import Email
from app.modules.identity.domain.value_objects.password_hash import PasswordHash


class RegisterUserUseCase:
    """Register a new password-authenticated user."""

    def __init__(
        self,
        uow: IdentityUnitOfWork,
        password_hasher: PasswordHasher,
    ) -> None:
        self._uow = uow
        self._password_hasher = password_hasher

    async def execute(self, command: RegisterUserInput) -> UserDTO:
        email = Email(command.email)

        if not isinstance(command.password, str) or not command.password.strip():
            raise InvalidPasswordError("Password cannot be empty.")

        password_hash = PasswordHash(self._password_hasher.hash(command.password))

        async with self._uow:
            if await self._uow.users.exists_by_email(email):
                raise DuplicateEmailError("Email is already registered.")

            user = User.register(
                email=email,
                password_hash=password_hash,
                display_name=command.display_name,
            )

            created = await self._uow.users.add(user)
            await self._uow.commit()

        return UserDTO.from_entity(created)
