"""Repositorio de auditoría: persiste AuditLog en PostgreSQL via SQLAlchemy."""
from __future__ import annotations

import logging
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.entities import AuditLog
from .orm_models import AuditLogModel

logger = logging.getLogger("nomina.audit")


class AuditRepository:
    """Inserta registros en audit_log (append-only)."""

    def __init__(self, session: AsyncSession) -> None:
        self._s = session

    async def insert(self, log: AuditLog) -> None:
        row = AuditLogModel(
            id=log.id,
            tenant_id=log.tenant_id,
            tabla_afectada=log.tabla_afectada,
            registro_id=log.registro_id,
            accion=log.accion.value,
            usuario_id=log.usuario_id,
            valores_antes=log.valores_antes,
            valores_despues=log.valores_despues,
            audit_metadata=log.metadata,
            timestamp=log.timestamp,
        )
        self._s.add(row)
        await self._s.flush()
        logger.info(
            "audit: %s %s.%s by user %s",
            log.accion.value,
            log.tabla_afectada,
            log.registro_id,
            log.usuario_id,
        )
