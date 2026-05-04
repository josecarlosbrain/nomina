"""TokenManager — refresh rotativo con detección de reuso (BR-AUTH-03)."""
from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta, timezone


class TokenReuseDetected(Exception):
    pass


class TokenManager:
    def __init__(self, refresh_repo) -> None:
        self.refresh_repo = refresh_repo

    @staticmethod
    def _hash(token: str) -> str:
        return hashlib.sha256(token.encode()).hexdigest()

    async def rotate(self, raw_token: str, user_id) -> str:
        existing = await self.refresh_repo.find_by_hash(self._hash(raw_token))
        if existing is None or existing.revoked:
            raise TokenReuseDetected("unknown or revoked token")
        if existing.used_at is not None:
            await self.refresh_repo.revoke_all_for_user(user_id)
            raise TokenReuseDetected("token already used — possible theft")
        await self.refresh_repo.mark_used(existing.id)
        new = secrets.token_urlsafe(48)
        await self.refresh_repo.save(
            user_id=user_id,
            token_hash=self._hash(new),
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        )
        return new
