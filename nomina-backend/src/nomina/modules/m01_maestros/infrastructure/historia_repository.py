"""Repositorios + ORM para historia de cargos y salarios.

Snapshots inmutables (BR-M01-04 + extensión 0018):
- ``historia_cargo`` se cierra con ``hasta`` cuando hay cambio.
- ``historia_salario`` igual; el trigger DB rechaza updates en filas con
  ``hasta IS NOT NULL`` (append-only sobre cerradas).
"""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    String,
    func,
    select,
    update,
)
from sqlalchemy.dialects.postgresql import NUMERIC, UUID as PgUUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base
from .orm_models import HistoriaCargoModel  # ya existente


class HistoriaSalarioModel(Base):
    __tablename__ = "historia_salario"
    __table_args__ = (
        Index("ix_hsal_vinc_desde", "tenant_id", "vinculacion_id", "desde"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("vinculacion.id"), nullable=False
    )
    salario: Mapped[Decimal] = mapped_column(NUMERIC(15, 2), nullable=False)
    desde: Mapped[date] = mapped_column(Date, nullable=False)
    hasta: Mapped[date | None] = mapped_column(Date, nullable=True)
    motivo: Mapped[str] = mapped_column(String(40), nullable=False)
    acto_soporte: Mapped[str | None] = mapped_column(String(255), nullable=True)
    usuario_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class HistoriaRepository:
    """Maneja transiciones inmutables de cargo y salario por vinculación."""

    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    # ---------------- Cargo ----------------

    async def listar_cargos(self, vinc_id: UUID) -> list[HistoriaCargoModel]:
        stmt = (
            select(HistoriaCargoModel)
            .where(
                HistoriaCargoModel.tenant_id == self._tenant_id,
                HistoriaCargoModel.vinculacion_id == vinc_id,
            )
            .order_by(HistoriaCargoModel.desde.desc())
        )
        res = await self._s.execute(stmt)
        return list(res.scalars().all())

    async def abrir_cargo(
        self,
        vinc_id: UUID,
        cargo_id: UUID,
        desde: date,
        motivo: str = "INICIAL",
    ) -> HistoriaCargoModel:
        row = HistoriaCargoModel(
            id=uuid4(),
            tenant_id=self._tenant_id,
            vinculacion_id=vinc_id,
            cargo_id=cargo_id,
            desde=desde,
            hasta=None,
            motivo=motivo,
        )
        self._s.add(row)
        await self._s.flush()
        return row

    async def cerrar_cargo_actual(self, vinc_id: UUID, hasta: date) -> Optional[HistoriaCargoModel]:
        stmt = select(HistoriaCargoModel).where(
            HistoriaCargoModel.tenant_id == self._tenant_id,
            HistoriaCargoModel.vinculacion_id == vinc_id,
            HistoriaCargoModel.hasta.is_(None),
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        if row is None:
            return None
        row.hasta = hasta
        await self._s.flush()
        return row

    # ---------------- Salario ----------------

    async def listar_salarios(self, vinc_id: UUID) -> list[HistoriaSalarioModel]:
        stmt = (
            select(HistoriaSalarioModel)
            .where(
                HistoriaSalarioModel.tenant_id == self._tenant_id,
                HistoriaSalarioModel.vinculacion_id == vinc_id,
            )
            .order_by(HistoriaSalarioModel.desde.desc())
        )
        res = await self._s.execute(stmt)
        return list(res.scalars().all())

    async def abrir_salario(
        self,
        vinc_id: UUID,
        salario: Decimal,
        desde: date,
        motivo: str = "INICIAL",
        acto_soporte: Optional[str] = None,
        usuario_id: Optional[UUID] = None,
    ) -> HistoriaSalarioModel:
        row = HistoriaSalarioModel(
            id=uuid4(),
            tenant_id=self._tenant_id,
            vinculacion_id=vinc_id,
            salario=salario,
            desde=desde,
            hasta=None,
            motivo=motivo,
            acto_soporte=acto_soporte,
            usuario_id=usuario_id,
        )
        self._s.add(row)
        await self._s.flush()
        return row

    async def cerrar_salario_actual(
        self, vinc_id: UUID, hasta: date
    ) -> Optional[HistoriaSalarioModel]:
        stmt = select(HistoriaSalarioModel).where(
            HistoriaSalarioModel.tenant_id == self._tenant_id,
            HistoriaSalarioModel.vinculacion_id == vinc_id,
            HistoriaSalarioModel.hasta.is_(None),
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        if row is None:
            return None
        row.hasta = hasta
        await self._s.flush()
        return row
