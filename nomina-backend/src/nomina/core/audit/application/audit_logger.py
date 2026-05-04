from __future__ import annotations

from typing import Any
from uuid import UUID, uuid4

from ..domain.entities import AuditAction, AuditLog

REQUIRED_METADATA = {"request_id", "ip", "user_agent"}


class AuditLogger:
    def __init__(self, repo) -> None:
        self.repo = repo

    async def log(
        self,
        *,
        tabla: str,
        registro_id: UUID,
        accion: AuditAction,
        usuario_id: UUID,
        tenant_id: UUID | None,
        valores_antes: dict[str, Any] | None,
        valores_despues: dict[str, Any] | None,
        metadata: dict[str, Any],
    ) -> None:
        missing = REQUIRED_METADATA - set(metadata.keys())
        if missing:
            raise ValueError(
                f"audit metadata missing required keys: {sorted(missing)}"
            )
        log = AuditLog(
            id=uuid4(),
            tenant_id=tenant_id,
            tabla_afectada=tabla,
            registro_id=registro_id,
            accion=accion,
            usuario_id=usuario_id,
            valores_antes=valores_antes,
            valores_despues=valores_despues,
            metadata=metadata,
        )
        await self.repo.insert(log)
