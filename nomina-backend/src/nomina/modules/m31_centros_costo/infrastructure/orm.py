"""ORM + Repository para Centros de Costo y Asignaciones."""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import NUMERIC, DateTime, ForeignKey, String, select, func
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base


class CentroCostoModel(Base):
    __tablename__ = "centro_costo"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    codigo: Mapped[str] = mapped_column(String(30), nullable=False)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    estado: Mapped[str] = mapped_column(String(10), nullable=False, default="ACTIVO")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )


class AsignacionCentroCostoModel(Base):
    __tablename__ = "asignacion_centro_costo"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    centro_costo_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("centro_costo.id"), nullable=False
    )
    porcentaje: Mapped[Decimal] = mapped_column(NUMERIC(5, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )


class CentroCostoRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tid = tenant_id

    async def add(self, **kw) -> CentroCostoModel:
        row = CentroCostoModel(id=uuid4(), tenant_id=self._tid, **kw)
        self._s.add(row)
        await self._s.flush()
        return row

    async def list_all(self) -> list[CentroCostoModel]:
        stmt = select(CentroCostoModel).where(CentroCostoModel.tenant_id == self._tid).order_by(CentroCostoModel.codigo)
        return list((await self._s.execute(stmt)).scalars().all())

    async def get(self, cc_id: UUID) -> CentroCostoModel | None:
        row = await self._s.get(CentroCostoModel, cc_id)
        if row is None or row.tenant_id != self._tid:
            return None
        return row

    async def update(self, cc_id: UUID, **kw) -> CentroCostoModel | None:
        row = await self.get(cc_id)
        if row is None:
            return None
        for k, v in kw.items():
            setattr(row, k, v)
        await self._s.flush()
        return row


class AsignacionRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tid = tenant_id

    async def list_by_vinculacion(self, vinculacion_id: UUID) -> list[AsignacionCentroCostoModel]:
        stmt = (
            select(AsignacionCentroCostoModel)
            .where(
                AsignacionCentroCostoModel.tenant_id == self._tid,
                AsignacionCentroCostoModel.vinculacion_id == vinculacion_id,
            )
        )
        return list((await self._s.execute(stmt)).scalars().all())

    async def set_asignaciones(
        self, vinculacion_id: UUID, asignaciones: list[dict]
    ) -> list[AsignacionCentroCostoModel]:
        """Reemplaza todas las asignaciones de un empleado. Valida que sumen 100%."""
        total = sum(Decimal(str(a["porcentaje"])) for a in asignaciones)
        if total != Decimal("100"):
            raise ValueError(f"Los porcentajes deben sumar 100%, suman {total}%")

        # Borrar existentes
        existing = await self.list_by_vinculacion(vinculacion_id)
        for row in existing:
            await self._s.delete(row)
        await self._s.flush()

        # Crear nuevas
        rows = []
        for a in asignaciones:
            row = AsignacionCentroCostoModel(
                id=uuid4(),
                tenant_id=self._tid,
                vinculacion_id=vinculacion_id,
                centro_costo_id=a["centro_costo_id"],
                porcentaje=Decimal(str(a["porcentaje"])),
            )
            self._s.add(row)
            rows.append(row)
        await self._s.flush()
        return rows

    async def list_all(self) -> list[AsignacionCentroCostoModel]:
        stmt = (
            select(AsignacionCentroCostoModel)
            .where(AsignacionCentroCostoModel.tenant_id == self._tid)
        )
        return list((await self._s.execute(stmt)).scalars().all())
