"""Repositorio + ORM para entidad_seguridad_social.

Catálogo unificado de EPS, AFP, FONDO_CESANTIAS, ARL, CCF y OPERADOR_PILA.
Tabla discriminada por ``tipo`` con tarifas opcionales para ARL/CCF.
"""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, String, UniqueConstraint, func, select
from sqlalchemy.dialects.postgresql import NUMERIC, UUID as PgUUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base


class TipoEntidad(str, Enum):
    EPS = "EPS"
    AFP = "AFP"
    FONDO_CESANTIAS = "FONDO_CESANTIAS"
    ARL = "ARL"
    CCF = "CCF"
    OPERADOR_PILA = "OPERADOR_PILA"


class EntidadSSModel(Base):
    __tablename__ = "entidad_seguridad_social"
    __table_args__ = (
        UniqueConstraint("tenant_id", "tipo", "codigo", name="uq_ent_tenant_tipo_codigo"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    tipo: Mapped[str] = mapped_column(String(20), nullable=False)
    codigo: Mapped[str] = mapped_column(String(20), nullable=False)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    nit: Mapped[str | None] = mapped_column(String(20), nullable=True)
    regimen: Mapped[str | None] = mapped_column(String(20), nullable=True)
    clase_riesgo: Mapped[str | None] = mapped_column(String(5), nullable=True)
    tarifa: Mapped[Decimal | None] = mapped_column(NUMERIC(8, 6), nullable=True)
    activa: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class EntidadRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def add(
        self,
        *,
        tipo: TipoEntidad,
        codigo: str,
        nombre: str,
        nit: Optional[str] = None,
        regimen: Optional[str] = None,
        clase_riesgo: Optional[str] = None,
        tarifa: Optional[Decimal] = None,
        activa: bool = True,
    ) -> EntidadSSModel:
        row = EntidadSSModel(
            id=uuid4(),
            tenant_id=self._tenant_id,
            tipo=tipo.value,
            codigo=codigo,
            nombre=nombre,
            nit=nit,
            regimen=regimen,
            clase_riesgo=clase_riesgo,
            tarifa=tarifa,
            activa=activa,
        )
        self._s.add(row)
        await self._s.flush()
        return row

    async def list_all(
        self,
        *,
        tipo: Optional[TipoEntidad] = None,
        solo_activas: bool = False,
    ) -> list[EntidadSSModel]:
        stmt = select(EntidadSSModel).where(EntidadSSModel.tenant_id == self._tenant_id)
        if tipo:
            stmt = stmt.where(EntidadSSModel.tipo == tipo.value)
        if solo_activas:
            stmt = stmt.where(EntidadSSModel.activa.is_(True))
        stmt = stmt.order_by(EntidadSSModel.tipo, EntidadSSModel.codigo)
        res = await self._s.execute(stmt)
        return list(res.scalars().all())

    async def get(self, ent_id: UUID) -> Optional[EntidadSSModel]:
        row = await self._s.get(EntidadSSModel, ent_id)
        if row is None or row.tenant_id != self._tenant_id:
            return None
        return row

    async def toggle_activa(self, ent_id: UUID) -> Optional[EntidadSSModel]:
        row = await self._s.get(EntidadSSModel, ent_id)
        if row is None or row.tenant_id != self._tenant_id:
            return None
        row.activa = not row.activa
        await self._s.flush()
        return row
