from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.modules.identity.api.dependencies import get_current_user
from app.modules.identity.api.schemas import (
    ChangePasswordRequest,
    ChannelIdentityResponse,
    LinkChannelIdentityRequest,
    RegisterUserRequest,
    TokenResponse,
    UserResponse,
)
from app.modules.identity.application.dtos import (
    ChangePasswordInput,
    LinkChannelIdentityInput,
    UserDTO,
)
from app.modules.identity.application.exceptions import (
    AuthenticationError,
    InvalidCurrentPasswordError,
    InvalidPasswordError,
)
from app.modules.identity.application.services.authentication_service import (
    AuthenticationService,
)
from app.modules.identity.application.services.channel_identity_service import (
    ChannelIdentityService,
)
from app.modules.identity.domain.exceptions import (
    ChannelIdentityNotFoundError,
    DuplicateChannelIdentityError,
    DuplicateEmailError,
    IdentityDomainError,
    InactiveUserError,
    InvalidChannelUserIdError,
    InvalidDisplayNameError,
    InvalidEmailError,
    InvalidPasswordHashError,
    UserNotFoundError,
)
from app.modules.identity.infrastructure.dependencies import (
    get_authentication_service,
    get_channel_identity_service,
)

auth_router = APIRouter(prefix="/auth", tags=["Authentication"])
users_router = APIRouter(prefix="/users", tags=["Users"])

# Application-level password errors are ValueErrors, not IdentityDomainError,
# so they are handled explicitly alongside domain errors at the API boundary.
_APPLICATION_ERRORS = (InvalidPasswordError, InvalidCurrentPasswordError)
_HANDLED_ERRORS = (IdentityDomainError, *_APPLICATION_ERRORS)


def _domain_error_to_http(exc: Exception) -> HTTPException:
    """Translate Identity domain/application errors into HTTP responses."""
    if isinstance(exc, (UserNotFoundError, ChannelIdentityNotFoundError)):
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )

    if isinstance(exc, (DuplicateEmailError, DuplicateChannelIdentityError)):
        return HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )

    if isinstance(exc, InactiveUserError):
        return HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        )

    if isinstance(
        exc,
        (
            InvalidEmailError,
            InvalidPasswordHashError,
            InvalidDisplayNameError,
            InvalidChannelUserIdError,
            InvalidPasswordError,
            InvalidCurrentPasswordError,
        ),
    ):
        return HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=str(exc),
    )


def _ensure_self(current_user: UserDTO, user_id: str) -> None:
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You may only manage your own account.",
        )


@auth_router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_user(
    payload: RegisterUserRequest,
    service: AuthenticationService = Depends(get_authentication_service),
) -> UserResponse:
    try:
        user = await service.register(
            email=payload.email,
            password=payload.password,
            display_name=payload.display_name,
        )
    except _HANDLED_ERRORS as exc:
        raise _domain_error_to_http(exc) from exc

    return UserResponse.from_dto(user)


@auth_router.post(
    "/token",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
)
@auth_router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
)
async def create_access_token(
    form: OAuth2PasswordRequestForm = Depends(),
    service: AuthenticationService = Depends(get_authentication_service),
) -> TokenResponse:
    try:
        result = await service.login_with_result(
            email=form.username,
            password=form.password,
        )
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    return TokenResponse(access_token=result.access_token)


@users_router.put(
    "/{user_id}/password",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
)
async def change_password(
    user_id: str,
    payload: ChangePasswordRequest,
    current_user: UserDTO = Depends(get_current_user),
    service: AuthenticationService = Depends(get_authentication_service),
) -> UserResponse:
    _ensure_self(current_user, user_id)

    try:
        user = await service.change_password(
            ChangePasswordInput(
                user_id=user_id,
                current_password=payload.current_password,
                new_password=payload.new_password,
            )
        )
    except _HANDLED_ERRORS as exc:
        raise _domain_error_to_http(exc) from exc

    return UserResponse.from_dto(user)


@users_router.post(
    "/{user_id}/channel-identities",
    response_model=ChannelIdentityResponse,
    status_code=status.HTTP_201_CREATED,
)
async def link_channel_identity(
    user_id: str,
    payload: LinkChannelIdentityRequest,
    current_user: UserDTO = Depends(get_current_user),
    service: ChannelIdentityService = Depends(get_channel_identity_service),
) -> ChannelIdentityResponse:
    _ensure_self(current_user, user_id)

    try:
        identity = await service.link_identity(
            LinkChannelIdentityInput(
                user_id=user_id,
                channel=payload.channel,
                channel_user_id=payload.channel_user_id,
            )
        )
    except _HANDLED_ERRORS as exc:
        raise _domain_error_to_http(exc) from exc

    return ChannelIdentityResponse.from_dto(identity)
