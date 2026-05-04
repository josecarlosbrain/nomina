"""ORM M13 — planilla y líneas PILA."""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import NUMERIC, UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base


class PlanillaPilaModel(Base):
    __tablename__ = "planilla_pila"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    periodo_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    tipo_planilla: Mapped[str] = mapped_column(String(2), nullable=False)
    total_aportes: Mapped[Decimal] = mapped_column(
        NUMERIC(18, 2), nullable=False, default=Decimal("0")
    )
    estado: Mapped[str] = mapped_column(String(15), nullable=False, default="BORRADOR")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class LineaPilaModel(Base):
    __tablename__ = "linea_pila"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    planilla_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("planilla_pila.id"), nullable=False
    )
    vinculacion_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    tipo_cotizante: Mapped[str] = mapped_column(String(2), nullable=False)
    novedad: Mapped[str | None] = mapped_column(String(5), nullable=True)
    ibc: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False)
    salud_empleado: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False, default=Decimal("0"))
    salud_empleador: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False, default=Decimal("0"))
    pension_empleado: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False, default=Decimal("0"))
    pension_empleador: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False, default=Decimal("0"))
    arl: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False, default=Decimal("0"))
    sena: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False, default=Decimal("0"))
    icbf: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False, default=Decimal("0"))
    ccf: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False, default=Decimal("0"))
