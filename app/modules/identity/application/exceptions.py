from __future__ import annotations


class AuthenticationError(Exception):
    """Raised when user authentication or token verification fails."""


class InvalidCredentialsError(AuthenticationError):
    """Raised when provided email or password credentials are invalid."""


class InvalidTokenError(AuthenticationError):
    """Raised when an access token is invalid, malformed, or expired."""


class InvalidPasswordError(ValueError):
    """Raised when a plaintext password fails application password policy."""


class InvalidCurrentPasswordError(ValueError):
    """Raised when the supplied current password does not match the stored one."""
