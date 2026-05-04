from __future__ import annotations

from contextvars import ContextVar
from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class TenantInfo:
    tenant_id: UUID | None
    user_id: UUID
    rol: str
    mfa_verified: bool


_ctx: ContextVar[TenantInfo | None] = ContextVar("tenant_ctx", default=None)


class TenantContext:
    @staticmethod
    def set(info: TenantInfo) -> None:
        _ctx.set(info)

    @staticmethod
    def current() -> TenantInfo | None:
        return _ctx.get()

    @staticmethod
    def reset() -> None:
        _ctx.set(None)
