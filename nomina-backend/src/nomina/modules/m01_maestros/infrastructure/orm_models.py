"""ORM models M01 — Maestros.

Tablas: empleado_persona, cargo, vinculacion, parametro_normativo, sindicato, historia_cargo.
Todas con tenant_id (excepto parametro_normativo global con tenant_id NULL) para RLS.
"""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base


class EmpleadoPersonaModel(Base):
    __tablename__ = "empleado_persona"
    __table_args__ = (
        UniqueConstraint("tenant_id", "cedula", name="uq_persona_tenant_cedula"),
        Index("ix_persona_tenant", "tenant_id"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False, index=True)
    cedula: Mapped[str] = mapped_column(String(20), nullable=False)
    tipo_documento: Mapped[str] = mapped_column(String(15), nullable=False)
    nombres: Mapped[str] = mapped_column(String(120), nullable=False)
    apellidos: Mapped[str] = mapped_column(String(120), nullable=False)
    fecha_nacimiento: Mapped[date] = mapped_column(Date, nullable=False)
    genero: Mapped[str] = mapped_column(String(20), nullable=False)
    # 0017 — contacto y demografía
    email: Mapped[str | None] = mapped_column(String(200), nullable=True)
    telefono: Mapped[str | None] = mapped_column(String(30), nullable=True)
    direccion: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ciudad_residencia: Mapped[str | None] = mapped_column(String(100), nullable=True)
    estado_civil: Mapped[str | None] = mapped_column(String(20), nullable=True)
    nivel_educativo: Mapped[str | None] = mapped_column(String(30), nullable=True)
    profesion: Mapped[str | None] = mapped_column(String(100), nullable=True)
    discapacidad: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    foto_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class CargoModel(Base):
    __tablename__ = "cargo"
    __table_args__ = (
        Index("ix_cargo_tenant_codigo", "tenant_id", "codigo"),
        Index("ix_cargo_vigencia", "tenant_id", "codigo", "vigencia_desde"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    codigo: Mapped[str] = mapped_column(String(40), nullable=False)
    denominacion: Mapped[str] = mapped_column(String(200), nullable=False)
    nivel: Mapped[str] = mapped_column(String(20), nullable=False)
    grado_salarial: Mapped[str] = mapped_column(String(10), nullable=False)
    asignacion_basica: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    clase_riesgo_arl: Mapped[str] = mapped_column(String(5), nullable=False)
    vigencia_desde: Mapped[date] = mapped_column(Date, nullable=False)
    vigencia_hasta: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class VinculacionModel(Base):
    __tablename__ = "vinculacion"
    __table_args__ = (
        Index("ix_vinc_tenant_persona", "tenant_id", "persona_id"),
        Index("ix_vinc_tenant_estado", "tenant_id", "estado"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    persona_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("empleado_persona.id"), nullable=False
    )
    cargo_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("cargo.id"), nullable=False
    )
    tipo_nomina_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    fecha_ingreso: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_retiro: Mapped[date | None] = mapped_column(Date, nullable=True)
    motivo_retiro: Mapped[str | None] = mapped_column(String(200), nullable=True)
    estado: Mapped[str] = mapped_column(String(20), nullable=False)
    regimen_pensional: Mapped[str] = mapped_column(String(10), nullable=False)
    afp_codigo: Mapped[str] = mapped_column(String(10), nullable=False)
    eps_codigo: Mapped[str] = mapped_column(String(10), nullable=False)
    cuenta_bancaria: Mapped[str] = mapped_column(String(30), nullable=False)
    banco_codigo: Mapped[str] = mapped_column(String(10), nullable=False)
    # 0017 — contrato + entidades + jornada + costos
    tipo_contrato: Mapped[str] = mapped_column(String(20), nullable=False, default="INDEFINIDO")
    fecha_fin_contrato: Mapped[date | None] = mapped_column(Date, nullable=True)
    salario_integral: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    salario_base: Mapped[Decimal | None] = mapped_column(Numeric(15, 2), nullable=True)
    arl_codigo: Mapped[str | None] = mapped_column(String(20), nullable=True)
    ccf_codigo: Mapped[str | None] = mapped_column(String(20), nullable=True)
    fondo_cesantias_codigo: Mapped[str | None] = mapped_column(String(20), nullable=True)
    tipo_jornada: Mapped[str] = mapped_column(String(20), nullable=False, default="TIEMPO_COMPLETO")
    horas_semanales: Mapped[int] = mapped_column(default=44)
    centro_costo: Mapped[str | None] = mapped_column(String(40), nullable=True)
    sede: Mapped[str | None] = mapped_column(String(100), nullable=True)
    auxilio_transporte_aplica: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    fecha_antiguedad_reconocida: Mapped[date | None] = mapped_column(Date, nullable=True)
    sindicato_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), nullable=True)
    jefe_vinculacion_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class ParametroNormativoModel(Base):
    __tablename__ = "parametro_normativo"
    __table_args__ = (
        Index("ix_param_codigo_fecha", "codigo", "vigencia_desde"),
        Index("ix_param_tenant_codigo", "tenant_id", "codigo"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), nullable=True)
    codigo: Mapped[str] = mapped_column(String(40), nullable=False)
    valor: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    vigencia_desde: Mapped[date] = mapped_column(Date, nullable=False)
    vigencia_hasta: Mapped[date | None] = mapped_column(Date, nullable=True)
    documento_soporte: Mapped[str] = mapped_column(String(255), nullable=False)
    metadata_json: Mapped[dict | None] = mapped_column("metadata", JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class SindicatoModel(Base):
    __tablename__ = "sindicato"
    __table_args__ = (
        UniqueConstraint("tenant_id", "codigo", name="uq_sind_tenant_codigo"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    codigo: Mapped[str] = mapped_column(String(40), nullable=False)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    convencion_vigente: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class HistoriaCargoModel(Base):
    """Snapshot inmutable de cambios de cargo en una vinculación (BR-M01-04)."""

    __tablename__ = "historia_cargo"
    __table_args__ = (
        Index("ix_histcargo_vinc", "tenant_id", "vinculacion_id"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("vinculacion.id"), nullable=False
    )
    cargo_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("cargo.id"), nullable=False
    )
    desde: Mapped[date] = mapped_column(Date, nullable=False)
    hasta: Mapped[date | None] = mapped_column(Date, nullable=True)
    motivo: Mapped[str] = mapped_column(String(200), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
