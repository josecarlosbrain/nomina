"""ORM M12 — liquidación definitiva y nómina electrónica DIAN."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import NUMERIC, UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base


class LiquidacionDefinitivaModel(Base):
    __tablename__ = "liquidacion_definitiva"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    fecha_ingreso: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_retiro: Mapped[date] = mapped_column(Date, nullable=False)
    causal: Mapped[str] = mapped_column(String(20), nullable=False)
    dias_trabajados: Mapped[int] = mapped_column(Integer, nullable=False)
    salario_base_liquidacion: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False)
    cesantias: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False)
    intereses_cesantias: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False)
    prima_servicios: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False)
    vacaciones: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False)
    indemnizacion_moratoria: Mapped[Decimal] = mapped_column(
        NUMERIC(18, 2), nullable=False, default=Decimal("0")
    )
    total: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False)
    estado: Mapped[str] = mapped_column(String(15), nullable=False, default="BORRADOR")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class DianNominaElectronicaModel(Base):
    __tablename__ = "dian_nomina_electronica"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    liquidacion_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True),
        ForeignKey("liquidacion_definitiva.id"),
        nullable=False,
    )
    numero: Mapped[str] = mapped_column(String(40), nullable=False)
    cune: Mapped[str] = mapped_column(String(128), nullable=False)
    fecha_generacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    xml: Mapped[str] = mapped_column(Text, nullable=False)
    estado_dian: Mapped[str] = mapped_column(String(20), nullable=False, default="PENDIENTE")
