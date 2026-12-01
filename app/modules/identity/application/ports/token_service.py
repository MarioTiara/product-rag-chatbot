from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class TokenPayloadDTO(BaseModel):
    """Decoded token payload returned by TokenService."""

    model_config = ConfigDict(frozen=True)

    subject: str
    expires_at: datetime | None = None


class TokenService(ABC):
    """Application port for issuing and validating access tokens."""

    @abstractmethod
    def create_access_token(
        self,
        *,
        subject: str,
        claims: dict[str, Any] | None = None,
    ) -> str:
        """Issue a signed access token for the given subject."""

    @abstractmethod
    def decode_access_token(self, token: str) -> TokenPayloadDTO:
        """Decode and validate a signed access token."""
