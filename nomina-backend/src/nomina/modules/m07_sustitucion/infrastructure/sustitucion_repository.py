"""M07 — Repository async para beneficiarios y asignaciones."""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.beneficiario import Beneficiario, TipoBeneficiario
from .orm_models import AsignacionSustitucionModel, BeneficiarioModel


def _to_domain(row: BeneficiarioModel) -> Beneficiario:
    return Beneficiario(
        id=row.id,
        nombre=row.nombre,
        tipo=TipoBeneficiario(row.tipo),
        fecha_nacimiento=row.fecha_nacimiento,
        convivencia_anios=row.convivencia_anios,
        tiempo_convivencia_dias=row.tiempo_convivencia_dias,
        estudiando=row.estudiando,
        invalidez=row.invalidez,
    )


class SustitucionRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def add_beneficiario(
        self, pensionado_id: UUID, beneficiario: Beneficiario
    ) -> Beneficiario:
        row = BeneficiarioModel(
            id=beneficiario.id,
            tenant_id=self._tenant_id,
            pensionado_id=pensionado_id,
            nombre=beneficiario.nombre,
            tipo=beneficiario.tipo.value,
            fecha_nacimiento=beneficiario.fecha_nacimiento,
            convivencia_anios=beneficiario.convivencia_anios,
            tiempo_convivencia_dias=beneficiario.tiempo_convivencia_dias,
            estudiando=beneficiario.estudiando,
            invalidez=beneficiario.invalidez,
        )
        self._s.add(row)
        await self._s.flush()
        return beneficiario

    async def get_beneficiario(self, beneficiario_id: UUID) -> Optional[Beneficiario]:
        stmt = select(BeneficiarioModel).where(
            BeneficiarioModel.id == beneficiario_id,
            BeneficiarioModel.tenant_id == self._tenant_id,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        return _to_domain(row) if row else None

    async def list_beneficiarios(
        self, pensionado_id: UUID, solo_vigentes: bool = True
    ) -> list[Beneficiario]:
        stmt = select(BeneficiarioModel).where(
            BeneficiarioModel.tenant_id == self._tenant_id,
            BeneficiarioModel.pensionado_id == pensionado_id,
        )
        if solo_vigentes:
            stmt = stmt.where(BeneficiarioModel.vigente.is_(True))
        res = await self._s.execute(stmt)
        return [_to_domain(r) for r in res.scalars().all()]

    async def add_asignacion(
        self,
        *,
        pensionado_id: UUID,
        beneficiario_id: UUID,
        periodo_id: UUID,
        mesada_base,
        proporcion,
        monto,
    ) -> UUID:
        from uuid import uuid4

        row = AsignacionSustitucionModel(
            id=uuid4(),
            tenant_id=self._tenant_id,
            pensionado_id=pensionado_id,
            beneficiario_id=beneficiario_id,
            periodo_id=periodo_id,
            mesada_base=mesada_base,
            proporcion=proporcion,
            monto=monto,
        )
        self._s.add(row)
        await self._s.flush()
        return row.id
