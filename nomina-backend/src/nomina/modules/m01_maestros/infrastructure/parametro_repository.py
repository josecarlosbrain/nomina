"""M01 — Repos async para ParametroNormativo y Sindicato."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.entities import ParametroNormativo
from .orm_models import ParametroNormativoModel, SindicatoModel


def _to_param(row: ParametroNormativoModel) -> ParametroNormativo:
    return ParametroNormativo(
        id=row.id,
        tenant_id=row.tenant_id,
        codigo=row.codigo,
        valor=Decimal(row.valor),
        vigencia_desde=row.vigencia_desde,
        vigencia_hasta=row.vigencia_hasta,
        documento_soporte=row.documento_soporte,
    )


class ParametroRepository:
    """RLS-aware: cuando se filtra por tenant_id devuelve overrides + globales."""

    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def add(
        self,
        codigo: str,
        valor: Decimal,
        vigencia_desde: date,
        documento_soporte: str,
        vigencia_hasta: Optional[date] = None,
        global_param: bool = False,
    ) -> ParametroNormativo:
        row = ParametroNormativoModel(
            id=uuid4(),
            tenant_id=None if global_param else self._tenant_id,
            codigo=codigo,
            valor=valor,
            vigencia_desde=vigencia_desde,
            vigencia_hasta=vigencia_hasta,
            documento_soporte=documento_soporte,
        )
        self._s.add(row)
        await self._s.flush()
        return _to_param(row)

    async def list_all(self) -> list[ParametroNormativo]:
        # RLS ya filtra por tenant + globales tenant_id IS NULL son visibles
        stmt = select(ParametroNormativoModel).order_by(
            ParametroNormativoModel.codigo,
            ParametroNormativoModel.vigencia_desde.desc(),
        )
        res = await self._s.execute(stmt)
        return [_to_param(r) for r in res.scalars().all()]

    async def list_by_codigo(self, codigo: str) -> list[ParametroNormativo]:
        """Todas las versiones de un código (globales + overrides) DESC."""
        stmt = (
            select(ParametroNormativoModel)
            .where(ParametroNormativoModel.codigo == codigo)
            .order_by(ParametroNormativoModel.vigencia_desde.desc())
        )
        res = await self._s.execute(stmt)
        return [_to_param(r) for r in res.scalars().all()]

    async def cerrar_vigencia(self, codigo: str, fecha_corte: date, global_param: bool) -> bool:
        """Cierra la versión abierta (vigencia_hasta NULL) de un código en
        ``fecha_corte``. Si ``global_param`` es True afecta el global, sino el
        override del tenant."""
        cond_tenant = (
            ParametroNormativoModel.tenant_id.is_(None)
            if global_param
            else ParametroNormativoModel.tenant_id == self._tenant_id
        )
        stmt = select(ParametroNormativoModel).where(
            ParametroNormativoModel.codigo == codigo,
            cond_tenant,
            ParametroNormativoModel.vigencia_hasta.is_(None),
            ParametroNormativoModel.vigencia_desde < fecha_corte,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        if row is None:
            return False
        row.vigencia_hasta = fecha_corte
        await self._s.flush()
        return True

    async def lookup_vigente(self, codigo: str, fecha: date) -> Optional[ParametroNormativo]:
        """Devuelve el override del tenant si existe, sino el global vigente."""
        stmt = (
            select(ParametroNormativoModel)
            .where(
                ParametroNormativoModel.codigo == codigo,
                ParametroNormativoModel.vigencia_desde <= fecha,
            )
            .order_by(
                # tenant override primero (NULL → globales last)
                ParametroNormativoModel.tenant_id.desc().nullslast(),
                ParametroNormativoModel.vigencia_desde.desc(),
            )
        )
        res = await self._s.execute(stmt)
        for row in res.scalars():
            if row.vigencia_hasta is None or fecha < row.vigencia_hasta:
                return _to_param(row)
        return None


class SindicatoRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def add(self, codigo: str, nombre: str, convencion_vigente: bool = False) -> dict:
        row = SindicatoModel(
            id=uuid4(),
            tenant_id=self._tenant_id,
            codigo=codigo,
            nombre=nombre,
            convencion_vigente=convencion_vigente,
        )
        self._s.add(row)
        await self._s.flush()
        return {
            "id": row.id,
            "codigo": row.codigo,
            "nombre": row.nombre,
            "convencion_vigente": row.convencion_vigente,
        }

    async def list_all(self) -> list[dict]:
        stmt = select(SindicatoModel).where(SindicatoModel.tenant_id == self._tenant_id).order_by(SindicatoModel.codigo)
        res = await self._s.execute(stmt)
        return [
            {
                "id": r.id,
                "codigo": r.codigo,
                "nombre": r.nombre,
                "convencion_vigente": r.convencion_vigente,
            }
            for r in res.scalars().all()
        ]
