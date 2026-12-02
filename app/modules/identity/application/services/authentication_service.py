from __future__ import annotations

from app.modules.identity.application.dtos.auth_dtos import (
    AuthenticatedUserDTO,
    AuthenticateUserInput,
    RegisterUserInput,
)
from app.modules.identity.application.dtos.password_dtos import (
    ChangePasswordInput,
)
from app.modules.identity.application.dtos.user_dtos import UserDTO
from app.modules.identity.application.exceptions import (
    AuthenticationError,
    InvalidTokenError,
)
from app.modules.identity.application.ports.password_hasher import (
    PasswordHasher,
)
from app.modules.identity.application.ports.token_service import TokenService
from app.modules.identity.application.ports.unit_of_work import (
    IdentityUnitOfWork,
)
from app.modules.identity.application.use_cases.authenticate_user import (
    AuthenticateUserUseCase,
)
from app.modules.identity.application.use_cases.change_password import (
    ChangePasswordUseCase,
)
from app.modules.identity.application.use_cases.get_user_by_id import (
    GetUserByIdUseCase,
)
from app.modules.identity.application.use_cases.register_user import (
    RegisterUserUseCase,
)
from app.modules.identity.domain.exceptions import InvalidUserIdError


class AuthenticationService:
    """Application service coordinating registration, login, and token validation."""

    def __init__(
        self,
        uow: IdentityUnitOfWork,
        password_hasher: PasswordHasher,
        token_service: TokenService,
    ) -> None:
        self._uow = uow
        self._password_hasher = password_hasher
        self._token_service = token_service
        self._register_use_case = RegisterUserUseCase(uow, password_hasher)
        self._authenticate_use_case = AuthenticateUserUseCase(
            uow, password_hasher, token_service
        )
        self._change_password_use_case = ChangePasswordUseCase(
            uow, password_hasher
        )
        self._get_user_by_id_use_case = GetUserByIdUseCase(uow)

    async def register(
        self,
        *,
        email: str,
        password: str,
        display_name: str | None = None,
    ) -> UserDTO:
        return await self._register_use_case.execute(
            RegisterUserInput(
                email=email,
                password=password,
                display_name=display_name,
            )
        )

    async def authenticate(
        self,
        email: str,
        password: str,
    ) -> UserDTO:
        result = await self._authenticate_use_case.execute(
            AuthenticateUserInput(email=email, password=password)
        )
        return result.user

    async def login(
        self,
        email: str,
        password: str,
    ) -> tuple[UserDTO, str]:
        """Authenticate and return (UserDTO, access_token) preserving router contract."""
        result = await self.login_with_result(email=email, password=password)
        return result.user, result.access_token

    async def login_with_result(
        self,
        *,
        email: str,
        password: str,
    ) -> AuthenticatedUserDTO:
        return await self._authenticate_use_case.execute(
            AuthenticateUserInput(email=email, password=password)
        )

    async def verify_token_and_get_user(self, token: str) -> UserDTO:
        """Decode a bearer access token and load the corresponding active user."""
        payload = self._token_service.decode_access_token(token)
        try:
            user = await self._get_user_by_id_use_case.execute(payload.subject)
        except InvalidUserIdError as exc:
            raise InvalidTokenError("Invalid token subject.") from exc

        if user is None or not user.is_active:
            raise InvalidTokenError("Token user does not exist or is inactive.")

        return user

    async def get_user_by_id(self, user_id: str) -> UserDTO | None:
        return await self._get_user_by_id_use_case.execute(user_id)

    async def change_password(
        self,
        command: ChangePasswordInput,
    ) -> UserDTO:
        return await self._change_password_use_case.execute(command)
