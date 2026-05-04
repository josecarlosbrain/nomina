"""ORM M07 — beneficiarios y asignaciones de sustitución pensional."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import Boolean, Date, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import NUMERIC, UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base


class BeneficiarioModel(Base):
    __tablename__ = "beneficiario_sustitucion"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    pensionado_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    nombre: Mapped[str] = mapped_column(String(255), nullable=False)
    tipo: Mapped[str] = mapped_column(String(25), nullable=False)
    fecha_nacimiento: Mapped[date] = mapped_column(Date, nullable=False)
    convivencia_anios: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    tiempo_convivencia_dias: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    estudiando: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    invalidez: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    vigente: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class AsignacionSustitucionModel(Base):
    __tablename__ = "asignacion_sustitucion"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    pensionado_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    beneficiario_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True),
        ForeignKey("beneficiario_sustitucion.id"),
        nullable=False,
    )
    periodo_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    mesada_base: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False)
    proporcion: Mapped[Decimal] = mapped_column(NUMERIC(10, 8), nullable=False)
    monto: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False)
