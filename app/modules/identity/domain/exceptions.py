from __future__ import annotations


class IdentityDomainError(Exception):
    """Base exception for errors in the Identity domain."""


class InvalidUserIdError(IdentityDomainError, ValueError):
    """Raised when a user identifier is empty or invalid."""


class InvalidEmailError(IdentityDomainError, ValueError):
    """Raised when an email address fails validation."""


class InvalidPasswordHashError(IdentityDomainError, ValueError):
    """Raised when a password hash is missing or invalid."""


class InvalidDisplayNameError(IdentityDomainError, ValueError):
    """Raised when a display name violates domain constraints."""


class InvalidChannelUserIdError(IdentityDomainError, ValueError):
    """Raised when an external channel user identifier is invalid."""


class InactiveUserError(IdentityDomainError):
    """Raised when an inactive user attempts a restricted action."""


class DuplicateEmailError(IdentityDomainError):
    """Raised when attempting to use an email already owned by another user."""


class DuplicateChannelIdentityError(IdentityDomainError):
    """Raised when an external channel identity is already linked."""


class UserNotFoundError(IdentityDomainError, LookupError):
    """Raised when a requested user cannot be found."""


class ChannelIdentityNotFoundError(IdentityDomainError, LookupError):
    """Raised when a requested channel identity cannot be found."""
