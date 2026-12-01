from __future__ import annotations

from functools import lru_cache

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.configs.config import Settings, get_settings
from app.modules.identity.application.ports.password_hasher import (
    PasswordHasher,
)
from app.modules.identity.application.ports.token_service import TokenService
from app.modules.identity.application.ports.unit_of_work import (
    IdentityUnitOfWork,
)
from app.modules.identity.application.services.authentication_service import (
    AuthenticationService,
)
from app.modules.identity.application.services.channel_identity_service import (
    ChannelIdentityService,
)
from app.modules.identity.application.services.user_service import UserService
from app.modules.identity.application.use_cases import (
    AuthenticateUserUseCase,
    GetUserByEmailUseCase,
    GetUserByIdUseCase,
    LinkChannelIdentityUseCase,
    RegisterUserUseCase,
    ResolveChannelIdentityUseCase,
    UpdateUserUseCase,
)
from app.modules.identity.contracts.facade import IdentityFacade
from app.modules.identity.domain.repositories.channel_identity_repository import (
    ChannelIdentityRepository,
)
from app.modules.identity.domain.repositories.user_repository import (
    UserRepository,
)
from app.modules.identity.infrastructure.persistence.repositories.sqlalchemy_channel_identity_repository import (
    SqlAlchemyChannelIdentityRepository,
)
from app.modules.identity.infrastructure.persistence.repositories.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)
from app.modules.identity.infrastructure.persistence.unit_of_work import (
    SqlAlchemyIdentityUnitOfWork,
)
from app.modules.identity.infrastructure.security.jwt_token_service import (
    JwtTokenService,
)
from app.modules.identity.infrastructure.security.pwdlib_password_hasher import (
    PwdlibPasswordHasher,
)
from app.shared.database.session import get_session


def get_user_repository(
    session: AsyncSession = Depends(get_session),
) -> UserRepository:
    return SqlAlchemyUserRepository(session)


def get_channel_identity_repository(
    session: AsyncSession = Depends(get_session),
) -> ChannelIdentityRepository:
    return SqlAlchemyChannelIdentityRepository(session)


def get_identity_unit_of_work(
    session: AsyncSession = Depends(get_session),
) -> IdentityUnitOfWork:
    return SqlAlchemyIdentityUnitOfWork(session=session)


@lru_cache(maxsize=1)
def get_password_hasher() -> PasswordHasher:
    return PwdlibPasswordHasher()


def get_token_service(
    settings: Settings = Depends(get_settings),
) -> TokenService:
    return JwtTokenService(settings=settings)


def get_register_user_use_case(
    uow: IdentityUnitOfWork = Depends(get_identity_unit_of_work),
    password_hasher: PasswordHasher = Depends(get_password_hasher),
) -> RegisterUserUseCase:
    return RegisterUserUseCase(uow=uow, password_hasher=password_hasher)


def get_authenticate_user_use_case(
    uow: IdentityUnitOfWork = Depends(get_identity_unit_of_work),
    password_hasher: PasswordHasher = Depends(get_password_hasher),
    token_service: TokenService = Depends(get_token_service),
) -> AuthenticateUserUseCase:
    return AuthenticateUserUseCase(
        uow=uow,
        password_hasher=password_hasher,
        token_service=token_service,
    )


def get_user_by_id_use_case(
    uow: IdentityUnitOfWork = Depends(get_identity_unit_of_work),
) -> GetUserByIdUseCase:
    return GetUserByIdUseCase(uow=uow)


def get_user_by_email_use_case(
    uow: IdentityUnitOfWork = Depends(get_identity_unit_of_work),
) -> GetUserByEmailUseCase:
    return GetUserByEmailUseCase(uow=uow)


def get_update_user_use_case(
    uow: IdentityUnitOfWork = Depends(get_identity_unit_of_work),
) -> UpdateUserUseCase:
    return UpdateUserUseCase(uow=uow)


def get_link_channel_identity_use_case(
    uow: IdentityUnitOfWork = Depends(get_identity_unit_of_work),
) -> LinkChannelIdentityUseCase:
    return LinkChannelIdentityUseCase(uow=uow)


def get_resolve_channel_identity_use_case(
    uow: IdentityUnitOfWork = Depends(get_identity_unit_of_work),
) -> ResolveChannelIdentityUseCase:
    return ResolveChannelIdentityUseCase(uow=uow)


def get_authentication_service(
    uow: IdentityUnitOfWork = Depends(get_identity_unit_of_work),
    password_hasher: PasswordHasher = Depends(get_password_hasher),
    token_service: TokenService = Depends(get_token_service),
) -> AuthenticationService:
    return AuthenticationService(
        uow=uow,
        password_hasher=password_hasher,
        token_service=token_service,
    )


def get_user_service(
    uow: IdentityUnitOfWork = Depends(get_identity_unit_of_work),
) -> UserService:
    return UserService(uow=uow)


def get_channel_identity_service(
    uow: IdentityUnitOfWork = Depends(get_identity_unit_of_work),
) -> ChannelIdentityService:
    return ChannelIdentityService(uow=uow)


def get_identity_facade(
    auth_service: AuthenticationService = Depends(get_authentication_service),
    user_service: UserService = Depends(get_user_service),
    channel_identity_service: ChannelIdentityService = Depends(
        get_channel_identity_service
    ),
) -> IdentityFacade:
    return IdentityFacade(
        auth_service=auth_service,
        user_service=user_service,
        channel_identity_service=channel_identity_service,
    )
