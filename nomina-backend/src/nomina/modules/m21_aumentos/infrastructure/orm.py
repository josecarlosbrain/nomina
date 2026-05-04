"""ORM + Repository para retroactivos pendientes."""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Date, NUMERIC, String, select
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base


class RetroactivoPendienteModel(Base):
    __tablename__ = "retroactivo_pendiente"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    tipo_nomina_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    periodo_pago_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    salario_anterior: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False)
    salario_nuevo: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False)
    fecha_vigencia: Mapped[datetime] = mapped_column(Date, nullable=False)
    fecha_decreto: Mapped[datetime] = mapped_column(Date, nullable=False)
    fecha_hasta: Mapped[datetime] = mapped_column(Date, nullable=False)
    monto_retroactivo: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False)
    tipo_concepto: Mapped[str] = mapped_column(String(30), nullable=False, default="RETROACTIVO")
    estado: Mapped[str] = mapped_column(String(20), nullable=False, default="PENDIENTE")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )


class RetroactivoRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tid = tenant_id

    async def add(self, **kw) -> RetroactivoPendienteModel:
        row = RetroactivoPendienteModel(id=uuid4(), tenant_id=self._tid, **kw)
        self._s.add(row)
        await self._s.flush()
        return row

    async def list_pendientes_por_periodo(self, periodo_id: UUID) -> list[RetroactivoPendienteModel]:
        stmt = (
            select(RetroactivoPendienteModel)
            .where(
                RetroactivoPendienteModel.tenant_id == self._tid,
                RetroactivoPendienteModel.periodo_pago_id == periodo_id,
                RetroactivoPendienteModel.estado == "PENDIENTE",
            )
        )
        return list((await self._s.execute(stmt)).scalars().all())

    async def marcar_liquidado(self, retro_id: UUID) -> None:
        row = await self._s.get(RetroactivoPendienteModel, retro_id)
        if row and row.tenant_id == self._tid:
            row.estado = "LIQUIDADO"
            await self._s.flush()

    async def list_all(self) -> list[RetroactivoPendienteModel]:
        stmt = (
            select(RetroactivoPendienteModel)
            .where(RetroactivoPendienteModel.tenant_id == self._tid)
            .order_by(RetroactivoPendienteModel.created_at.desc())
        )
        return list((await self._s.execute(stmt)).scalars().all())
