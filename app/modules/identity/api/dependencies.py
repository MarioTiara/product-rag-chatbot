from __future__ import annotations

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.modules.identity.application.dtos import UserDTO
from app.modules.identity.application.exceptions import InvalidTokenError
from app.modules.identity.application.services.authentication_service import (
    AuthenticationService,
)
from app.modules.identity.infrastructure.dependencies import (
    get_authentication_service,
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    service: AuthenticationService = Depends(get_authentication_service),
) -> UserDTO:
    """Resolve the authenticated user from a bearer access token."""
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired access token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        return await service.verify_token_and_get_user(token)
    except InvalidTokenError as exc:
        raise unauthorized from exc
