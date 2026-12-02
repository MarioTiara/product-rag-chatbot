from __future__ import annotations

from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.modules.identity.api.router import auth_router, users_router
from app.modules.identity.application.ports.password_hasher import (
    PasswordHasher,
)
from app.modules.identity.application.ports.token_service import (
    TokenPayloadDTO,
    TokenService,
)
from app.modules.identity.application.services.authentication_service import (
    AuthenticationService,
)
from app.modules.identity.application.services.channel_identity_service import (
    ChannelIdentityService,
)
from app.modules.identity.domain.entities.channel_identity import (
    ChannelIdentity,
)
from app.modules.identity.domain.entities.user import User
from app.modules.identity.domain.exceptions import (
    ChannelIdentityNotFoundError,
    DuplicateChannelIdentityError,
    DuplicateEmailError,
    UserNotFoundError,
)
from app.modules.identity.domain.repositories.channel_identity_repository import (
    ChannelIdentityRepository,
)
from app.modules.identity.domain.repositories.user_repository import (
    UserRepository,
)
from app.modules.identity.domain.value_objects.channel_user_id import (
    ChannelUserId,
)
from app.modules.identity.domain.value_objects.email import Email
from app.modules.identity.domain.value_objects.user_id import UserId
from app.modules.identity.infrastructure.dependencies import (
    get_authentication_service,
    get_channel_identity_service,
)
from app.shared.domain.enums.channel_type import ChannelType


def utc_now() -> datetime:
    return datetime(2026, 1, 1, tzinfo=timezone.utc)


class InMemoryUserRepository(UserRepository):
    def __init__(self) -> None:
        self.items: dict[str, User] = {}

    async def get_by_id(self, user_id: UserId) -> User | None:
        return self.items.get(user_id.value)

    async def get_by_email(self, email: Email) -> User | None:
        for user in self.items.values():
            if user.email is not None and user.email == email:
                return user
        return None

    async def exists_by_email(self, email: Email) -> bool:
        return await self.get_by_email(email) is not None

    async def add(self, user: User) -> User:
        if user.email is not None and await self.exists_by_email(user.email):
            raise DuplicateEmailError("Email is already registered.")
        self.items[user.id.value] = user
        return user

    async def update(self, user: User) -> User:
        if user.id.value not in self.items:
            raise UserNotFoundError(f"User '{user.id.value}' not found.")
        self.items[user.id.value] = user
        return user

    async def delete(self, user_id: UserId) -> None:
        self.items.pop(user_id.value, None)


class InMemoryChannelIdentityRepository(ChannelIdentityRepository):
    def __init__(self) -> None:
        self.items: dict[int, ChannelIdentity] = {}
        self._next_id = 1

    async def get_by_id(self, identity_id: int) -> ChannelIdentity | None:
        return self.items.get(identity_id)

    async def get_by_user_id(self, user_id: UserId) -> list[ChannelIdentity]:
        return [
            item
            for item in self.items.values()
            if item.user_id == user_id
        ]

    async def get_by_channel_user(
        self,
        channel: ChannelType,
        channel_user_id: ChannelUserId,
    ) -> ChannelIdentity | None:
        for item in self.items.values():
            if item.matches_external(channel, channel_user_id):
                return item
        return None

    async def exists(
        self,
        channel: ChannelType,
        channel_user_id: ChannelUserId,
    ) -> bool:
        return await self.get_by_channel_user(channel, channel_user_id) is not None

    async def add(self, identity: ChannelIdentity) -> ChannelIdentity:
        if await self.exists(identity.channel, identity.channel_user_id):
            raise DuplicateChannelIdentityError(
                "External channel identity is already linked."
            )
        stored = ChannelIdentity(
            id=self._next_id,
            user_id=identity.user_id,
            channel=identity.channel,
            channel_user_id=identity.channel_user_id,
            created_at=identity.created_at,
        )
        self.items[self._next_id] = stored
        self._next_id += 1
        return stored

    async def update(self, identity: ChannelIdentity) -> ChannelIdentity:
        if identity.id is None or identity.id not in self.items:
            raise ChannelIdentityNotFoundError("not found")
        self.items[identity.id] = identity
        return identity

    async def delete(self, identity_id: int) -> None:
        self.items.pop(identity_id, None)


class InMemoryIdentityUnitOfWork:
    def __init__(self) -> None:
        self.users = InMemoryUserRepository()
        self.channel_identities = InMemoryChannelIdentityRepository()
        self.commits = 0

    async def __aenter__(self) -> InMemoryIdentityUnitOfWork:
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        pass

    async def commit(self) -> None:
        self.commits += 1

    async def rollback(self) -> None:
        pass


class FakePasswordHasher(PasswordHasher):
    def hash(self, plain_password: str) -> str:
        return f"hashed::{plain_password}"

    def verify(self, plain_password: str, password_hash: str) -> bool:
        return password_hash == f"hashed::{plain_password}"


class FakeTokenService(TokenService):
    def create_access_token(self, *, subject: str, claims=None) -> str:
        return f"token::{subject}"

    def decode_access_token(self, token: str) -> TokenPayloadDTO:
        from app.modules.identity.application.exceptions import (
            InvalidTokenError,
        )

        if not token.startswith("token::"):
            raise InvalidTokenError("Invalid token.")
        return TokenPayloadDTO(subject=token.split("::", 1)[1])


def build_client():
    uow = InMemoryIdentityUnitOfWork()
    hasher = FakePasswordHasher()
    tokens = FakeTokenService()

    auth_service = AuthenticationService(
        uow=uow,
        password_hasher=hasher,
        token_service=tokens,
    )
    channel_service = ChannelIdentityService(uow=uow)

    app = FastAPI()
    app.include_router(auth_router)
    app.include_router(users_router)
    app.dependency_overrides[get_authentication_service] = lambda: auth_service
    app.dependency_overrides[get_channel_identity_service] = (
        lambda: channel_service
    )

    return TestClient(app), uow


def register(client: TestClient, email: str = "user@example.com") -> dict:
    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "secret-1",
            "display_name": "Test User",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def login(client: TestClient, email: str = "user@example.com", password: str = "secret-1") -> str:
    response = client.post(
        "/auth/token",
        data={"username": email, "password": password},
    )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_register_user_success_without_sensitive_fields() -> None:
    client, uow = build_client()

    body = register(client)

    assert body["email"] == "user@example.com"
    assert body["display_name"] == "Test User"
    assert body["is_active"] is True
    assert "password" not in body
    assert "password_hash" not in body
    assert len(uow.users.items) == 1


def test_register_duplicate_email_returns_conflict() -> None:
    client, _ = build_client()
    register(client)

    response = client.post(
        "/auth/register",
        json={"email": "user@example.com", "password": "another"},
    )

    assert response.status_code == 409


def test_register_invalid_email_returns_bad_request() -> None:
    client, _ = build_client()

    response = client.post(
        "/auth/register",
        json={"email": "not-an-email", "password": "secret-1"},
    )

    assert response.status_code == 400


def test_register_missing_password_returns_validation_error() -> None:
    client, _ = build_client()

    response = client.post(
        "/auth/register",
        json={"email": "user@example.com"},
    )

    assert response.status_code == 422


def test_token_generation_success() -> None:
    client, _ = build_client()
    user = register(client)

    response = client.post(
        "/auth/token",
        data={"username": "user@example.com", "password": "secret-1"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"] == f"token::{user['id']}"


def test_login_alias_generates_token() -> None:
    client, _ = build_client()
    register(client)

    response = client.post(
        "/auth/login",
        data={"username": "user@example.com", "password": "secret-1"},
    )

    assert response.status_code == 200
    assert response.json()["access_token"].startswith("token::")


def test_token_generation_invalid_credentials_returns_unauthorized() -> None:
    client, _ = build_client()
    register(client)

    response = client.post(
        "/auth/token",
        data={"username": "user@example.com", "password": "wrong"},
    )

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_change_password_success_and_rotation() -> None:
    client, _ = build_client()
    user = register(client)
    token = login(client)

    response = client.put(
        f"/users/{user['id']}/password",
        json={"current_password": "secret-1", "new_password": "secret-2"},
        headers=auth_headers(token),
    )

    assert response.status_code == 200
    assert "password" not in response.json()

    # New password works, old one no longer does.
    assert client.post(
        "/auth/token",
        data={"username": "user@example.com", "password": "secret-2"},
    ).status_code == 200
    assert client.post(
        "/auth/token",
        data={"username": "user@example.com", "password": "secret-1"},
    ).status_code == 401


def test_change_password_wrong_current_returns_bad_request() -> None:
    client, _ = build_client()
    user = register(client)
    token = login(client)

    response = client.put(
        f"/users/{user['id']}/password",
        json={"current_password": "wrong", "new_password": "secret-2"},
        headers=auth_headers(token),
    )

    assert response.status_code == 400


def test_change_password_empty_new_password_returns_bad_request() -> None:
    client, _ = build_client()
    user = register(client)
    token = login(client)

    response = client.put(
        f"/users/{user['id']}/password",
        json={"current_password": "secret-1", "new_password": "   "},
        headers=auth_headers(token),
    )

    assert response.status_code == 400


def test_change_password_for_other_user_returns_forbidden() -> None:
    client, _ = build_client()
    register(client)
    token = login(client)

    response = client.put(
        "/users/someone-else/password",
        json={"current_password": "secret-1", "new_password": "secret-2"},
        headers=auth_headers(token),
    )

    assert response.status_code == 403


def test_change_password_requires_authentication() -> None:
    client, _ = build_client()
    user = register(client)

    response = client.put(
        f"/users/{user['id']}/password",
        json={"current_password": "secret-1", "new_password": "secret-2"},
    )

    assert response.status_code == 401


def test_link_channel_identity_success() -> None:
    client, uow = build_client()
    user = register(client)
    token = login(client)

    response = client.post(
        f"/users/{user['id']}/channel-identities",
        json={"channel": "telegram", "channel_user_id": "tg-123"},
        headers=auth_headers(token),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["user_id"] == user["id"]
    assert body["channel"] == "telegram"
    assert body["channel_user_id"] == "tg-123"
    assert body["id"] == 1
    assert len(uow.channel_identities.items) == 1


def test_link_channel_identity_duplicate_returns_conflict() -> None:
    client, _ = build_client()
    user = register(client)
    token = login(client)
    payload = {"channel": "telegram", "channel_user_id": "tg-123"}

    first = client.post(
        f"/users/{user['id']}/channel-identities",
        json=payload,
        headers=auth_headers(token),
    )
    second = client.post(
        f"/users/{user['id']}/channel-identities",
        json=payload,
        headers=auth_headers(token),
    )

    assert first.status_code == 201
    assert second.status_code == 409


def test_link_channel_identity_for_other_user_returns_forbidden() -> None:
    client, _ = build_client()
    register(client)
    token = login(client)

    response = client.post(
        "/users/someone-else/channel-identities",
        json={"channel": "telegram", "channel_user_id": "tg-123"},
        headers=auth_headers(token),
    )

    assert response.status_code == 403


def test_link_channel_identity_blank_user_id_returns_validation_error() -> None:
    client, _ = build_client()
    user = register(client)
    token = login(client)

    response = client.post(
        f"/users/{user['id']}/channel-identities",
        json={"channel": "telegram", "channel_user_id": "   "},
        headers=auth_headers(token),
    )

    assert response.status_code == 422


def test_link_channel_identity_unsupported_channel_returns_validation_error() -> None:
    client, _ = build_client()
    user = register(client)
    token = login(client)

    response = client.post(
        f"/users/{user['id']}/channel-identities",
        json={"channel": "carrier-pigeon", "channel_user_id": "pidgeon-1"},
        headers=auth_headers(token),
    )

    assert response.status_code == 422


def test_link_channel_identity_missing_target_user_returns_forbidden() -> None:
    client, _ = build_client()
    register(client)
    token = login(client)

    # Linking for an arbitrary user id is rejected before the service call.
    response = client.post(
        "/users/missing-user/channel-identities",
        json={"channel": "telegram", "channel_user_id": "tg-123"},
        headers=auth_headers(token),
    )

    assert response.status_code == 403
