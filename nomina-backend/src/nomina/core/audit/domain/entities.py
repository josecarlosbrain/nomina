from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import UUID


class AuditAction(str, Enum):
    INSERT = "INSERT"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    CONFIRM = "CONFIRM"
    QUERY = "QUERY"


@dataclass(frozen=True)
class AuditLog:
    id: UUID
    tenant_id: UUID | None
    tabla_afectada: str
    registro_id: UUID
    accion: AuditAction
    usuario_id: UUID
    valores_antes: dict[str, Any] | None
    valores_despues: dict[str, Any] | None
    metadata: dict[str, Any]
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
