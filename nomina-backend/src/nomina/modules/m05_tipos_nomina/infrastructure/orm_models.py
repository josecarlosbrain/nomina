"""ORM M05 — TipoNomina y Pensionado."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import Date, DateTime, ForeignKey, Numeric, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base


class TipoNominaModel(Base):
    __tablename__ = "tipo_nomina"
    __table_args__ = (
        UniqueConstraint("tenant_id", "codigo", name="uq_tipo_nomina_codigo"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    codigo: Mapped[str] = mapped_column(String(30), nullable=False)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    periodicidad: Mapped[str] = mapped_column(String(15), nullable=False)
    quincena_descuentos: Mapped[str] = mapped_column(
        String(10), nullable=False, server_default="SEGUNDA"
    )  # PRIMERA, SEGUNDA, AMBAS
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class PensionadoModel(Base):
    __tablename__ = "pensionado"

    vinculacion_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("vinculacion.id"), primary_key=True
    )
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    regimen: Mapped[str] = mapped_column(String(20), nullable=False)
    fecha_reconocimiento: Mapped[date] = mapped_column(Date, nullable=False)
    mesada: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
