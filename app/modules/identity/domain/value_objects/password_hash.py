from __future__ import annotations

from dataclasses import dataclass

from app.modules.identity.domain.exceptions import InvalidPasswordHashError


@dataclass(frozen=True, slots=True)
class PasswordHash:
    """Opaque password hash value object with redacted representation."""

    value: str

    def __post_init__(self) -> None:
        if not isinstance(self.value, str):
            raise InvalidPasswordHashError("Password hash must be a string.")

        normalized = self.value.strip()
        if not normalized:
            raise InvalidPasswordHashError("Password hash cannot be empty.")

        if len(normalized) > 255:
            raise InvalidPasswordHashError(
                "Password hash cannot exceed 255 characters."
            )

        object.__setattr__(self, "value", normalized)

    def __repr__(self) -> str:
        return "PasswordHash('***')"

    def __str__(self) -> str:
        return "***"
