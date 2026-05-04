"""Dotación — ORM models."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, Integer, Numeric, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import ARRAY, UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from .....shared.database import Base


class ArticuloDotacionModel(Base):
    __tablename__ = "articulo_dotacion"
    __table_args__ = (Index("ix_art_dot_tenant", "tenant_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    tipo: Mapped[str] = mapped_column(String(20), nullable=False)
    tallas_disponibles: Mapped[list[str]] = mapped_column(ARRAY(String(10)), nullable=False, default=list)
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class TallaEmpleadoModel(Base):
    __tablename__ = "talla_empleado"
    __table_args__ = (Index("ix_talla_vinc", "tenant_id", "vinculacion_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("vinculacion.id"), nullable=False)
    tipo_prenda: Mapped[str] = mapped_column(String(30), nullable=False)
    talla: Mapped[str] = mapped_column(String(10), nullable=False)
    fecha_registro: Mapped[date] = mapped_column(Date, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ProveedorDotacionModel(Base):
    __tablename__ = "proveedor_dotacion"
    __table_args__ = (
        UniqueConstraint("tenant_id", "nit", name="uq_prov_nit"),
        Index("ix_prov_tenant", "tenant_id"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    razon_social: Mapped[str] = mapped_column(String(200), nullable=False)
    nit: Mapped[str] = mapped_column(String(20), nullable=False)
    contacto_nombre: Mapped[str | None] = mapped_column(String(120), nullable=True)
    contacto_telefono: Mapped[str | None] = mapped_column(String(30), nullable=True)
    contacto_email: Mapped[str | None] = mapped_column(String(200), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class OrdenCompraModel(Base):
    __tablename__ = "orden_compra"
    __table_args__ = (Index("ix_oc_tenant", "tenant_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    proveedor_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("proveedor_dotacion.id"), nullable=False)
    estado: Mapped[str] = mapped_column(String(20), nullable=False, default="borrador")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class LineaOrdenCompraModel(Base):
    __tablename__ = "linea_orden_compra"
    __table_args__ = (Index("ix_loc_orden", "orden_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    orden_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("orden_compra.id"), nullable=False)
    articulo_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("articulo_dotacion.id"), nullable=False)
    talla: Mapped[str] = mapped_column(String(10), nullable=False)
    cantidad: Mapped[int] = mapped_column(Integer, nullable=False)
    valor_unitario: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)


class EntregaDotacionModel(Base):
    __tablename__ = "entrega_dotacion"
    __table_args__ = (
        Index("ix_entrega_vinc", "tenant_id", "vinculacion_id"),
        Index("ix_entrega_anio", "tenant_id", "anio", "periodo_anual"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("vinculacion.id"), nullable=False)
    articulo_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("articulo_dotacion.id"), nullable=False)
    talla: Mapped[str] = mapped_column(String(10), nullable=False)
    fecha_entrega: Mapped[date] = mapped_column(Date, nullable=False)
    periodo_anual: Mapped[int] = mapped_column(Integer, nullable=False)
    anio: Mapped[int] = mapped_column(Integer, nullable=False)
    constancia_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    rechazada: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    motivo_rechazo: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
