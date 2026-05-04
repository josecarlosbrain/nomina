"""M02 — Repos async para Concepto, FormulaVersion, ConceptoAplicabilidad."""
from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.concepto import Concepto, TipoConcepto
from .orm_models import (
    ConceptoAplicabilidadModel,
    ConceptoModel,
    FormulaVersionModel,
)


def _to_concepto(row: ConceptoModel) -> Concepto:
    return Concepto(
        id=row.id,
        tenant_id=row.tenant_id,
        concept_code=row.concept_code,
        concept_name=row.concept_name,
        tipo=TipoConcepto(row.tipo),
        formula=row.formula,
        depends_on=list(row.depends_on or []),
        priority=row.priority,
        rounding_rule=row.rounding_rule,
        is_salary_factor=row.is_salary_factor,
        enters_ibc=row.enters_ibc,
        enters_parafiscal_base=row.enters_parafiscal_base,
        is_taxable=row.is_taxable,
        legal_basis=row.legal_basis,
        vigencia_desde=row.vigencia_desde,
        vigencia_hasta=row.vigencia_hasta,
        applies_to_nomina_types=list(row.applies_to_nomina_types or []),
        grupo=getattr(row, "grupo", "OTROS"),
    )


class ConceptoRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def add(self, c: Concepto) -> Concepto:
        row = ConceptoModel(
            id=c.id,
            tenant_id=self._tenant_id,
            concept_code=c.concept_code,
            concept_name=c.concept_name,
            tipo=c.tipo.value,
            formula=c.formula,
            depends_on=c.depends_on,
            priority=c.priority,
            rounding_rule=c.rounding_rule,
            is_salary_factor=c.is_salary_factor,
            enters_ibc=c.enters_ibc,
            enters_parafiscal_base=c.enters_parafiscal_base,
            is_taxable=c.is_taxable,
            legal_basis=c.legal_basis,
            vigencia_desde=c.vigencia_desde,
            vigencia_hasta=c.vigencia_hasta,
            applies_to_nomina_types=c.applies_to_nomina_types,
        )
        self._s.add(row)
        await self._s.flush()
        return c

    async def get(self, concepto_id: UUID) -> Optional[Concepto]:
        stmt = select(ConceptoModel).where(
            ConceptoModel.id == concepto_id,
            ConceptoModel.tenant_id == self._tenant_id,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        return _to_concepto(row) if row else None

    async def get_by_code(self, code: str) -> Optional[Concepto]:
        stmt = select(ConceptoModel).where(
            ConceptoModel.concept_code == code,
            ConceptoModel.tenant_id == self._tenant_id,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        return _to_concepto(row) if row else None

    async def list_all(self) -> list[Concepto]:
        stmt = (
            select(ConceptoModel)
            .where(ConceptoModel.tenant_id == self._tenant_id)
            .order_by(ConceptoModel.priority, ConceptoModel.concept_code)
        )
        res = await self._s.execute(stmt)
        return [_to_concepto(r) for r in res.scalars().all()]

    async def update_formula(
        self,
        concepto: Concepto,
        nueva_formula: str,
        usuario_id: UUID,
        acto_soporte: str,
    ) -> Concepto:
        """Actualiza la fórmula y registra el snapshot en formula_version (BR-M02-08)."""
        row = await self._s.get(ConceptoModel, concepto.id)
        if row is None:
            return concepto
        formula_anterior = row.formula

        # Append-only: snapshot inmutable
        last_version = await self._s.execute(
            select(FormulaVersionModel)
            .where(FormulaVersionModel.concepto_id == concepto.id)
            .order_by(FormulaVersionModel.version_number.desc())
        )
        prev = last_version.scalar()
        next_n = (prev.version_number + 1) if prev else 1

        self._s.add(
            FormulaVersionModel(
                id=uuid4(),
                tenant_id=self._tenant_id,
                concepto_id=concepto.id,
                version_number=next_n,
                formula_anterior=formula_anterior,
                formula_nueva=nueva_formula,
                usuario_id=usuario_id,
                acto_soporte=acto_soporte,
            )
        )
        row.formula = nueva_formula
        await self._s.flush()
        return await self.get(concepto.id)  # type: ignore[return-value]

    async def historial_formulas(self, concepto_id: UUID) -> list[FormulaVersionModel]:
        stmt = (
            select(FormulaVersionModel)
            .where(
                FormulaVersionModel.concepto_id == concepto_id,
                FormulaVersionModel.tenant_id == self._tenant_id,
            )
            .order_by(FormulaVersionModel.version_number.desc())
        )
        res = await self._s.execute(stmt)
        return list(res.scalars().all())


class ConceptoAplicabilidadRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def add(
        self,
        concepto_id: UUID,
        tipo_nomina_id: UUID,
        aplica_desde: date,
        aplica_hasta: Optional[date] = None,
    ) -> None:
        row = ConceptoAplicabilidadModel(
            concepto_id=concepto_id,
            tipo_nomina_id=tipo_nomina_id,
            tenant_id=self._tenant_id,
            aplica_desde=aplica_desde,
            aplica_hasta=aplica_hasta,
        )
        self._s.add(row)
        await self._s.flush()

    async def list_for_concepto(self, concepto_id: UUID) -> list[ConceptoAplicabilidadModel]:
        stmt = select(ConceptoAplicabilidadModel).where(
            ConceptoAplicabilidadModel.concepto_id == concepto_id,
            ConceptoAplicabilidadModel.tenant_id == self._tenant_id,
        )
        res = await self._s.execute(stmt)
        return list(res.scalars().all())
