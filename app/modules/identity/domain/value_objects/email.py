from __future__ import annotations

import re
from dataclasses import dataclass

from app.modules.identity.domain.exceptions import InvalidEmailError

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass(frozen=True, slots=True)
class Email:
    """Normalized, validated email address value object."""

    value: str

    def __post_init__(self) -> None:
        if not isinstance(self.value, str):
            raise InvalidEmailError("Email must be a string.")

        normalized = self.value.strip().lower()
        if not normalized:
            raise InvalidEmailError("Email cannot be empty.")

        if len(normalized) > 255:
            raise InvalidEmailError("Email cannot exceed 255 characters.")

        if not _EMAIL_PATTERN.fullmatch(normalized):
            raise InvalidEmailError(f"Invalid email format: '{self.value}'.")

        object.__setattr__(self, "value", normalized)

    def __str__(self) -> str:
        return self.value
