"""ORM extras del empleado: beneficiarios, conceptos individuales, documentos."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, Boolean, Date, DateTime, ForeignKey, Index, String, func
from sqlalchemy.dialects.postgresql import NUMERIC, UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base


class BeneficiarioFamiliarModel(Base):
    __tablename__ = "beneficiario_familiar"
    __table_args__ = (Index("ix_benef_vinc", "tenant_id", "vinculacion_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("vinculacion.id"), nullable=False
    )
    tipo: Mapped[str] = mapped_column(String(20), nullable=False)
    nombres: Mapped[str] = mapped_column(String(200), nullable=False)
    documento: Mapped[str | None] = mapped_column(String(20), nullable=True)
    fecha_nacimiento: Mapped[date | None] = mapped_column(Date, nullable=True)
    genero: Mapped[str | None] = mapped_column(String(5), nullable=True)
    convive: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    dependencia_economica: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    aplica_subsidio_ccf: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    aplica_eps: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    aplica_sustitucion_pensional: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class ConceptoEmpleadoModel(Base):
    __tablename__ = "concepto_empleado"
    __table_args__ = (Index("ix_conc_emp_vinc", "tenant_id", "vinculacion_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("vinculacion.id"), nullable=False
    )
    concept_code: Mapped[str] = mapped_column(String(40), nullable=False)
    valor: Mapped[Decimal] = mapped_column(NUMERIC(18, 2), nullable=False)
    vigencia_desde: Mapped[date] = mapped_column(Date, nullable=False)
    vigencia_hasta: Mapped[date | None] = mapped_column(Date, nullable=True)
    recurrente: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    nota: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class DocumentoEmpleadoModel(Base):
    __tablename__ = "documento_empleado"
    __table_args__ = (Index("ix_doc_emp_vinc", "tenant_id", "vinculacion_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("vinculacion.id"), nullable=False
    )
    tipo: Mapped[str] = mapped_column(String(40), nullable=False)
    nombre: Mapped[str] = mapped_column(String(255), nullable=False)
    url: Mapped[str] = mapped_column(String(1000), nullable=False)
    hash_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    size_bytes: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
