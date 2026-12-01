from __future__ import annotations

from app.modules.identity.application.dtos.auth_dtos import (
    AuthenticatedUserDTO,
    AuthenticateUserInput,
)
from app.modules.identity.application.dtos.user_dtos import UserDTO
from app.modules.identity.application.exceptions import InvalidCredentialsError
from app.modules.identity.application.ports.password_hasher import (
    PasswordHasher,
)
from app.modules.identity.application.ports.token_service import TokenService
from app.modules.identity.application.ports.unit_of_work import (
    IdentityUnitOfWork,
)
from app.modules.identity.domain.exceptions import (
    InactiveUserError,
    InvalidEmailError,
    InvalidPasswordHashError,
)
from app.modules.identity.domain.value_objects.email import Email


class AuthenticateUserUseCase:
    """Verify user credentials and issue an access token."""

    def __init__(
        self,
        uow: IdentityUnitOfWork,
        password_hasher: PasswordHasher,
        token_service: TokenService,
    ) -> None:
        self._uow = uow
        self._password_hasher = password_hasher
        self._token_service = token_service

    async def execute(
        self,
        command: AuthenticateUserInput,
    ) -> AuthenticatedUserDTO:
        if not command.password:
            raise InvalidCredentialsError("Invalid email or password")

        try:
            email = Email(command.email)
        except InvalidEmailError as exc:
            raise InvalidCredentialsError("Invalid email or password") from exc

        async with self._uow:
            user = await self._uow.users.get_by_email(email)

        if user is None:
            raise InvalidCredentialsError("Invalid email or password")

        try:
            stored_hash = user.ensure_can_authenticate()
        except (InactiveUserError, InvalidPasswordHashError) as exc:
            raise InvalidCredentialsError("Invalid email or password") from exc

        if not self._password_hasher.verify(command.password, stored_hash.value):
            raise InvalidCredentialsError("Invalid email or password")

        access_token = self._token_service.create_access_token(
            subject=user.id.value,
        )

        return AuthenticatedUserDTO(
            user=UserDTO.from_entity(user),
            access_token=access_token,
        )
