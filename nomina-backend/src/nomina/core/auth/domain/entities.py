from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from .exceptions import AccountLockedError
from .value_objects import Role

LOCKOUT_THRESHOLD = int(os.environ.get("AUTH_LOCKOUT_THRESHOLD", "5"))
LOCKOUT_DURATION = timedelta(minutes=int(os.environ.get("AUTH_LOCKOUT_DURATION_MINUTES", "15")))


@dataclass
class User:
    id: UUID
    tenant_id: UUID | None
    email: str
    password_hash: str
    nombre_completo: str
    rol: Role
    activo: bool = True
    failed_login_attempts: int = 0
    locked_until: datetime | None = None
    last_login_at: datetime | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @classmethod
    def new(
        cls,
        email: str,
        password_hash: str,
        nombre: str,
        rol: Role,
        tenant_id: UUID | None,
    ) -> "User":
        return cls(
            id=uuid4(),
            tenant_id=tenant_id,
            email=email,
            password_hash=password_hash,
            nombre_completo=nombre,
            rol=rol,
        )

    def assert_can_login(self, now: datetime | None = None) -> None:
        now = now or datetime.now(timezone.utc)
        if self.locked_until and self.locked_until > now:
            raise AccountLockedError(f"locked until {self.locked_until.isoformat()}")

    def register_failed_login(self, now: datetime | None = None) -> None:
        now = now or datetime.now(timezone.utc)
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= LOCKOUT_THRESHOLD:
            self.locked_until = now + LOCKOUT_DURATION

    def register_successful_login(self, now: datetime | None = None) -> None:
        now = now or datetime.now(timezone.utc)
        self.failed_login_attempts = 0
        self.locked_until = None
        self.last_login_at = now


@dataclass
class ConfirmationToken:
    id: UUID
    user_id: str
    operation: str
    issued_at: datetime
    expires_at: datetime
    consumed_at: datetime | None = None
