"""ORM + Repository para Convenios y Suscripciones."""
from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import NUMERIC, Date, DateTime, String, select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base


class ConvenioModel(Base):
    __tablename__ = "convenio"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(nullable=False)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    proveedor: Mapped[str] = mapped_column(String(200), nullable=False)
    descripcion: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    valor_cuota: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False)
    periodicidad: Mapped[str] = mapped_column(String(20), nullable=False, default="MENSUAL")
    estado: Mapped[str] = mapped_column(String(20), nullable=False, default="ACTIVO")
    fecha_creacion: Mapped[date] = mapped_column(Date, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )


class SuscripcionConvenioModel(Base):
    __tablename__ = "suscripcion_convenio"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(nullable=False)
    convenio_id: Mapped[UUID] = mapped_column(nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(nullable=False)
    estado: Mapped[str] = mapped_column(String(20), nullable=False, default="ACTIVA")
    fecha_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_fin: Mapped[date] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )


class ConvenioRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tid = tenant_id

    async def add(self, **kw) -> ConvenioModel:
        row = ConvenioModel(id=uuid4(), tenant_id=self._tid, **kw)
        self._s.add(row)
        await self._s.flush()
        return row

    async def get(self, convenio_id: UUID) -> ConvenioModel | None:
        return await self._s.get(ConvenioModel, convenio_id)

    async def list_all(self) -> list[ConvenioModel]:
        stmt = (
            select(ConvenioModel)
            .where(ConvenioModel.tenant_id == self._tid)
            .order_by(ConvenioModel.nombre)
        )
        return list((await self._s.execute(stmt)).scalars().all())

    async def update(self, convenio_id: UUID, **kw) -> ConvenioModel | None:
        row = await self.get(convenio_id)
        if row is None or row.tenant_id != self._tid:
            return None
        for k, v in kw.items():
            setattr(row, k, v)
        await self._s.flush()
        return row


class SuscripcionRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tid = tenant_id

    async def add(self, **kw) -> SuscripcionConvenioModel:
        row = SuscripcionConvenioModel(id=uuid4(), tenant_id=self._tid, **kw)
        self._s.add(row)
        await self._s.flush()
        return row

    async def list_by_convenio(self, convenio_id: UUID) -> list[SuscripcionConvenioModel]:
        stmt = (
            select(SuscripcionConvenioModel)
            .where(
                SuscripcionConvenioModel.tenant_id == self._tid,
                SuscripcionConvenioModel.convenio_id == convenio_id,
            )
            .order_by(SuscripcionConvenioModel.fecha_inicio.desc())
        )
        return list((await self._s.execute(stmt)).scalars().all())

    async def list_by_vinculacion(self, vinculacion_id: UUID) -> list[SuscripcionConvenioModel]:
        stmt = (
            select(SuscripcionConvenioModel)
            .where(
                SuscripcionConvenioModel.tenant_id == self._tid,
                SuscripcionConvenioModel.vinculacion_id == vinculacion_id,
            )
            .order_by(SuscripcionConvenioModel.fecha_inicio.desc())
        )
        return list((await self._s.execute(stmt)).scalars().all())

    async def get(self, suscripcion_id: UUID) -> SuscripcionConvenioModel | None:
        return await self._s.get(SuscripcionConvenioModel, suscripcion_id)

    async def cambiar_estado(self, suscripcion_id: UUID, estado: str, fecha_fin: date | None = None) -> SuscripcionConvenioModel | None:
        row = await self.get(suscripcion_id)
        if row is None or row.tenant_id != self._tid:
            return None
        row.estado = estado
        if fecha_fin:
            row.fecha_fin = fecha_fin
        await self._s.flush()
        return row

    async def count_activas(self, convenio_id: UUID) -> int:
        stmt = (
            select(func.count())
            .select_from(SuscripcionConvenioModel)
            .where(
                SuscripcionConvenioModel.tenant_id == self._tid,
                SuscripcionConvenioModel.convenio_id == convenio_id,
                SuscripcionConvenioModel.estado == "ACTIVA",
            )
        )
        return (await self._s.execute(stmt)).scalar() or 0
