"""ORM models para M11 Embargos judiciales."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, String, func, select
from sqlalchemy.dialects.postgresql import NUMERIC, UUID as PgUUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base


class JuzgadoModel(Base):
    __tablename__ = "juzgado"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    ciudad: Mapped[str] = mapped_column(String(100), nullable=False)
    tipo: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class EmbargoModel(Base):
    __tablename__ = "embargo"
    __table_args__ = (
        Index("ix_embargo_tenant_vinc_estado", "tenant_id", "vinculacion_id", "estado"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    categoria: Mapped[str] = mapped_column(String(30), nullable=False)
    estado: Mapped[str] = mapped_column(String(20), nullable=False)
    monto_total: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False, default=Decimal("0"))
    monto_pagado: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False, default=Decimal("0"))
    cuota_mensual_fija: Mapped[Decimal | None] = mapped_column(NUMERIC(18, 2), nullable=True)
    cuenta_judicial: Mapped[str] = mapped_column(String(40), nullable=False)
    numero_proceso: Mapped[str] = mapped_column(String(60), nullable=False)
    despacho: Mapped[str] = mapped_column(String(200), nullable=False)
    fecha_auto: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_notificacion: Mapped[date | None] = mapped_column(Date, nullable=True)
    oficio_digital_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    incluye_primas: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    incluye_liquidacion: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    juzgado_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("juzgado.id"), nullable=True)
    demandante_nombre: Mapped[str | None] = mapped_column(String(200), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class ComprobanteEmbargoModel(Base):
    __tablename__ = "comprobante_embargo"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    embargo_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("embargo.id"), nullable=False
    )
    periodo_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    monto_aplicado: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False)
    cuenta_judicial: Mapped[str] = mapped_column(String(40), nullable=False)
    numero_consignacion: Mapped[str | None] = mapped_column(String(40), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class JuzgadoRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tid = tenant_id

    async def add(self, **kw) -> JuzgadoModel:
        row = JuzgadoModel(id=uuid4(), tenant_id=self._tid, **kw)
        self._s.add(row)
        await self._s.flush()
        return row

    async def list_all(self) -> list[JuzgadoModel]:
        stmt = select(JuzgadoModel).where(JuzgadoModel.tenant_id == self._tid).order_by(JuzgadoModel.nombre)
        return list((await self._s.execute(stmt)).scalars().all())

    async def get(self, juzgado_id: UUID) -> JuzgadoModel | None:
        row = await self._s.get(JuzgadoModel, juzgado_id)
        if row is None or row.tenant_id != self._tid:
            return None
        return row

    async def delete(self, juzgado_id: UUID) -> bool:
        row = await self.get(juzgado_id)
        if row is None:
            return False
        await self._s.delete(row)
        await self._s.flush()
        return True


class EmbargoRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def add(self, **kwargs) -> EmbargoModel:
        row = EmbargoModel(id=uuid4(), tenant_id=self._tenant_id, **kwargs)
        self._s.add(row)
        await self._s.flush()
        return row

    async def get(self, embargo_id: UUID) -> EmbargoModel | None:
        row = await self._s.get(EmbargoModel, embargo_id)
        if row is None or row.tenant_id != self._tenant_id:
            return None
        return row

    async def list_by_vinculacion(self, vinculacion_id: UUID) -> list[EmbargoModel]:
        stmt = (
            select(EmbargoModel)
            .where(
                EmbargoModel.tenant_id == self._tenant_id,
                EmbargoModel.vinculacion_id == vinculacion_id,
            )
            .order_by(EmbargoModel.fecha_auto.desc())
        )
        res = await self._s.execute(stmt)
        return list(res.scalars().all())

    async def list_all(self) -> list[EmbargoModel]:
        stmt = (
            select(EmbargoModel)
            .where(EmbargoModel.tenant_id == self._tenant_id)
            .order_by(EmbargoModel.fecha_auto.desc())
        )
        res = await self._s.execute(stmt)
        return list(res.scalars().all())

    async def cambiar_estado(self, embargo_id: UUID, nuevo: str) -> EmbargoModel | None:
        row = await self.get(embargo_id)
        if row is None:
            return None
        row.estado = nuevo
        await self._s.flush()
        return row
