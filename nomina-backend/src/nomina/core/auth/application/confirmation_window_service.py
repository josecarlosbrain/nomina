from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from ..domain.entities import ConfirmationToken
from ..domain.exceptions import (
    ConfirmationAlreadyUsedError,
    ConfirmationExpiredError,
    ConfirmationTooFastError,
)

MIN_AGE = timedelta(seconds=5)
TTL = timedelta(minutes=5)


class ConfirmationWindowService:
    def __init__(self, repo) -> None:
        self.repo = repo

    def issue(self, user_id: str, operation: str, now: datetime | None = None) -> UUID:
        now = now or datetime.now(timezone.utc)
        token = ConfirmationToken(
            id=uuid4(),
            user_id=user_id,
            operation=operation,
            issued_at=now,
            expires_at=now + TTL,
        )
        self.repo.save(token)
        return token.id

    def consume(self, token_id: UUID, now: datetime | None = None) -> None:
        now = now or datetime.now(timezone.utc)
        token = self.repo.find(token_id)
        if token is None:
            raise ConfirmationExpiredError("token not found")
        if token.consumed_at is not None:
            raise ConfirmationAlreadyUsedError("token already consumed")
        if now > token.expires_at:
            raise ConfirmationExpiredError("token expired")
        if now - token.issued_at < MIN_AGE:
            raise ConfirmationTooFastError("confirmation under 5 seconds")
        token.consumed_at = now
        self.repo.save(token)
