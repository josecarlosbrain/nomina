"""M22 — Repository async para portal."""
from __future__ import annotations

from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.sesion_empleado import EstadoVinculacionPortal, SesionEmpleado
from .orm_models import PortalAuditLogModel, PortalSesionModel


class PortalRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def get_sesion(self, vinculacion_id: UUID) -> Optional[SesionEmpleado]:
        stmt = select(PortalSesionModel).where(
            PortalSesionModel.tenant_id == self._tenant_id,
            PortalSesionModel.vinculacion_id == vinculacion_id,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        if row is None:
            return None
        return SesionEmpleado(
            tenant_id=row.tenant_id,
            vinculacion_id=row.vinculacion_id,
            estado=EstadoVinculacionPortal(row.estado),
            fecha_retiro=row.fecha_retiro,
        )

    async def upsert_sesion(self, sesion: SesionEmpleado) -> None:
        stmt = select(PortalSesionModel).where(
            PortalSesionModel.tenant_id == self._tenant_id,
            PortalSesionModel.vinculacion_id == sesion.vinculacion_id,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        if row is None:
            row = PortalSesionModel(
                id=uuid4(),
                tenant_id=self._tenant_id,
                vinculacion_id=sesion.vinculacion_id,
                estado=sesion.estado.value,
                fecha_retiro=sesion.fecha_retiro,
            )
            self._s.add(row)
        else:
            row.estado = sesion.estado.value
            row.fecha_retiro = sesion.fecha_retiro
        await self._s.flush()

    async def append_audit(
        self,
        vinculacion_id: UUID,
        motivo: str,
        recurso: str,
        detalle: Optional[dict] = None,
    ) -> UUID:
        row = PortalAuditLogModel(
            id=uuid4(),
            tenant_id=self._tenant_id,
            vinculacion_id=vinculacion_id,
            motivo=motivo,
            recurso=recurso,
            detalle=detalle,
        )
        self._s.add(row)
        await self._s.flush()
        return row.id
