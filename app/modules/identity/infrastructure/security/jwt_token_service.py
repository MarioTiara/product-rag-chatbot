from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from jwt import PyJWTError

from app.core.configs.config import Settings, get_settings
from app.modules.identity.application.exceptions import InvalidTokenError
from app.modules.identity.application.ports.token_service import (
    TokenPayloadDTO,
    TokenService,
)


class JwtTokenService(TokenService):
    """JWT TokenService implementation using centralized application settings."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    def create_access_token(
        self,
        *,
        subject: str,
        claims: dict[str, Any] | None = None,
    ) -> str:
        expires_at = datetime.now(timezone.utc) + timedelta(
            minutes=self._settings.access_token_expire_minutes
        )

        payload: dict[str, Any] = {
            **(claims or {}),
            "sub": subject,
            "exp": expires_at,
        }

        return jwt.encode(
            payload,
            self._settings.jwt_secret_key.get_secret_value(),
            algorithm=self._settings.jwt_algorithm,
        )

    def decode_access_token(self, token: str) -> TokenPayloadDTO:
        try:
            decoded = jwt.decode(
                token,
                self._settings.jwt_secret_key.get_secret_value(),
                algorithms=[self._settings.jwt_algorithm],
            )
        except PyJWTError as exc:
            raise InvalidTokenError("Invalid or expired access token.") from exc

        subject = decoded.get("sub")
        if not isinstance(subject, str) or not subject.strip():
            raise InvalidTokenError("Token subject is missing or invalid.")

        exp_raw = decoded.get("exp")
        expires_at = (
            datetime.fromtimestamp(exp_raw, tz=timezone.utc)
            if isinstance(exp_raw, (int, float))
            else None
        )

        return TokenPayloadDTO(subject=subject, expires_at=expires_at)
