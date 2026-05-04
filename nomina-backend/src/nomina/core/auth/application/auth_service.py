"""AuthService — orquesta login (BR-AUTH-01/02) emitiendo tokens via JWTProvider."""
from __future__ import annotations

import hashlib
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from ..domain.entities import User
from ..domain.exceptions import (
    AccountLockedError,
    InvalidCredentialsError,
)
from ..domain.value_objects import JWTClaims, Role
from ..infrastructure.password_hasher import verify_password


@dataclass
class TokenPair:
    access_token: str
    refresh_token: str


class AuthService:
    def __init__(
        self,
        user_repo,
        refresh_repo,
        jwt_provider,
        rate_limiter,
        audit_logger,
    ) -> None:
        self.user_repo = user_repo
        self.refresh_repo = refresh_repo
        self.jwt_provider = jwt_provider
        self.rate_limiter = rate_limiter
        self.audit_logger = audit_logger

    async def login(
        self, email: str, password: str, *, ip: str, user_agent: str, request_id: str
    ) -> TokenPair:
        if not self.rate_limiter.hit(f"login:{ip}"):
            raise InvalidCredentialsError("rate limited")

        user: User | None = await self.user_repo.find_by_email(email)
        if user is None:
            raise InvalidCredentialsError("invalid credentials")

        user.assert_can_login()

        if not verify_password(password, user.password_hash):
            user.register_failed_login()
            await self.user_repo.save(user)
            raise InvalidCredentialsError("invalid credentials")

        user.register_successful_login()
        await self.user_repo.save(user)

        claims = JWTClaims.build(
            user_id=str(user.id),
            tenant_id=str(user.tenant_id) if user.tenant_id else None,
            rol=user.rol,
            mfa_verified=False,
        )
        access_token = self.jwt_provider.encode(claims)

        raw = secrets.token_urlsafe(48)
        token_hash = hashlib.sha256(raw.encode()).hexdigest()
        await self.refresh_repo.save(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        )

        return TokenPair(access_token=access_token, refresh_token=raw)
