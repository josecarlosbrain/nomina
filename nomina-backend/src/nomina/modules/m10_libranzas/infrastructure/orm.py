"""ORM models para M10 Libranzas (Ley 1527/2012)."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import Date, DateTime, Index, Integer, String, func, select
from sqlalchemy.dialects.postgresql import NUMERIC, UUID as PgUUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base


class LibranzaModel(Base):
    __tablename__ = "libranza"
    __table_args__ = (
        Index("ix_libranza_tenant_vinc", "tenant_id", "vinculacion_id"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    numero_operadora: Mapped[str] = mapped_column(String(40), nullable=False)
    codigo_runeol: Mapped[str] = mapped_column(String(40), nullable=False, default="")
    operadora_nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    tipo_cuota: Mapped[str] = mapped_column(String(20), nullable=False)
    valor_cuota: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False)
    cuotas_totales: Mapped[int] = mapped_column(Integer, nullable=False)
    cuotas_pagadas: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    fecha_primera_cuota: Mapped[date] = mapped_column(Date, nullable=False)
    periodicidad: Mapped[str] = mapped_column(String(15), nullable=False)
    cuenta_bancaria: Mapped[str] = mapped_column(String(30), nullable=False)
    autorizacion_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    estado: Mapped[str] = mapped_column(String(20), nullable=False, default="ACTIVA")
    fecha_registro: Mapped[date] = mapped_column(Date, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class LibranzaRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def add(self, **kwargs) -> LibranzaModel:
        row = LibranzaModel(id=uuid4(), tenant_id=self._tenant_id, **kwargs)
        self._s.add(row)
        await self._s.flush()
        return row

    async def get(self, libranza_id: UUID) -> LibranzaModel | None:
        row = await self._s.get(LibranzaModel, libranza_id)
        if row is None or row.tenant_id != self._tenant_id:
            return None
        return row

    async def list_by_vinculacion(self, vinculacion_id: UUID) -> list[LibranzaModel]:
        stmt = (
            select(LibranzaModel)
            .where(
                LibranzaModel.tenant_id == self._tenant_id,
                LibranzaModel.vinculacion_id == vinculacion_id,
            )
            .order_by(LibranzaModel.fecha_registro.desc())
        )
        res = await self._s.execute(stmt)
        return list(res.scalars().all())

    async def list_all(self) -> list[LibranzaModel]:
        stmt = (
            select(LibranzaModel)
            .where(LibranzaModel.tenant_id == self._tenant_id)
            .order_by(LibranzaModel.fecha_registro.desc())
        )
        res = await self._s.execute(stmt)
        return list(res.scalars().all())

    async def cambiar_estado(self, libranza_id: UUID, nuevo: str) -> LibranzaModel | None:
        row = await self.get(libranza_id)
        if row is None:
            return None
        row.estado = nuevo
        await self._s.flush()
        return row
