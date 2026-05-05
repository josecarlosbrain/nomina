"""Manuales de Funciones — SQLAlchemy async repository."""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.entities import (
    ActoAdministrativo, CompetenciaCargo, Equivalencia, FuncionCargo,
    ManualFunciones, NivelDominioRequerido, RequisitoCargo, TipoExperienciaReq,
)
from .orm import (
    CompetenciaCargoModel, EquivalenciaRequisitoModel, FuncionCargoModel,
    ManualFuncionesModel, RequisitoCargoModel,
)


class ManualRepository:
    def __init__(self, session: AsyncSession):
        self._s = session

    async def save(self, e: ManualFunciones) -> ManualFunciones:
        acto = e.acto_administrativo
        m = ManualFuncionesModel(
            id=e.id, tenant_id=e.tenant_id, cargo_id=e.cargo_id,
            version=e.version, proposito=e.proposito,
            contribuciones=e.contribuciones,
            conocimientos_basicos=e.conocimientos_basicos,
            conocimientos_esenciales=e.conocimientos_esenciales,
            codigo_dafp=e.codigo_dafp, denominacion_dafp=e.denominacion_dafp,
            grado=e.grado, nivel_jerarquico=e.nivel_jerarquico,
            acto_tipo=acto.tipo if acto else None,
            acto_numero=acto.numero if acto else None,
            acto_fecha=acto.fecha if acto else None,
            vigencia_desde=e.vigencia_desde, es_borrador=e.es_borrador,
        )
        self._s.add(m)
        for f in e.funciones_esenciales:
            self._s.add(FuncionCargoModel(id=f.id, tenant_id=e.tenant_id, manual_id=e.id, descripcion=f.descripcion, orden=f.orden))
        for c in e.competencias:
            self._s.add(CompetenciaCargoModel(id=c.id, tenant_id=e.tenant_id, manual_id=e.id, competencia_id=c.competencia_id, nivel_dominio=c.nivel_dominio.value))
        if e.requisito:
            r = e.requisito
            self._s.add(RequisitoCargoModel(
                id=r.id, tenant_id=e.tenant_id, manual_id=e.id,
                nivel_educativo_minimo_id=r.nivel_educativo_minimo_id,
                areas_conocimiento=r.areas_conocimiento,
                experiencia_minima_meses=r.experiencia_minima_meses,
                tipo_experiencia=r.tipo_experiencia.value,
            ))
            for eq in r.equivalencias:
                self._s.add(EquivalenciaRequisitoModel(
                    id=eq.id, tenant_id=e.tenant_id, manual_id=e.id,
                    descripcion=eq.descripcion, meses_experiencia=eq.meses_experiencia,
                    tipo_experiencia=eq.tipo_experiencia.value,
                    nivel_educativo_equivalente_id=eq.nivel_educativo_equivalente_id,
                ))
        await self._s.flush()
        return e

    async def get(self, id: UUID) -> Optional[ManualFunciones]:
        row = await self._s.get(ManualFuncionesModel, id)
        if not row:
            return None
        return await self._load_full(row)

    async def obtener_vigente(self, cargo_id: UUID) -> Optional[ManualFunciones]:
        q = select(ManualFuncionesModel).where(
            ManualFuncionesModel.cargo_id == cargo_id,
            ManualFuncionesModel.es_borrador.is_(False),
        ).order_by(ManualFuncionesModel.version.desc()).limit(1)
        row = (await self._s.execute(q)).scalars().first()
        if not row:
            return None
        return await self._load_full(row)

    async def listar_versiones(self, cargo_id: UUID) -> list[ManualFunciones]:
        q = select(ManualFuncionesModel).where(
            ManualFuncionesModel.cargo_id == cargo_id,
        ).order_by(ManualFuncionesModel.version.desc())
        rows = (await self._s.execute(q)).scalars().all()
        return [ManualFunciones(
            id=r.id, tenant_id=r.tenant_id, cargo_id=r.cargo_id,
            version=r.version, proposito=r.proposito, es_borrador=r.es_borrador,
            vigencia_desde=r.vigencia_desde,
        ) for r in rows]

    async def next_version(self, cargo_id: UUID) -> int:
        q = select(ManualFuncionesModel.version).where(
            ManualFuncionesModel.cargo_id == cargo_id,
        ).order_by(ManualFuncionesModel.version.desc()).limit(1)
        v = (await self._s.execute(q)).scalar()
        return (v or 0) + 1

    async def update(self, e: ManualFunciones) -> ManualFunciones:
        row = await self._s.get(ManualFuncionesModel, e.id)
        if row:
            row.proposito = e.proposito
            row.contribuciones = e.contribuciones
            row.conocimientos_basicos = e.conocimientos_basicos
            row.conocimientos_esenciales = e.conocimientos_esenciales
            row.es_borrador = e.es_borrador
            row.vigencia_desde = e.vigencia_desde
            if e.acto_administrativo:
                row.acto_tipo = e.acto_administrativo.tipo
                row.acto_numero = e.acto_administrativo.numero
                row.acto_fecha = e.acto_administrativo.fecha
            await self._s.flush()
        return e

    async def delete_borrador(self, id: UUID) -> bool:
        row = await self._s.get(ManualFuncionesModel, id)
        if row and row.es_borrador:
            await self._s.delete(row)
            await self._s.flush()
            return True
        return False

    async def _load_full(self, row: ManualFuncionesModel) -> ManualFunciones:
        fq = select(FuncionCargoModel).where(FuncionCargoModel.manual_id == row.id).order_by(FuncionCargoModel.orden)
        funciones = [FuncionCargo(id=f.id, manual_id=f.manual_id, descripcion=f.descripcion, orden=f.orden) for f in (await self._s.execute(fq)).scalars().all()]

        cq = select(CompetenciaCargoModel).where(CompetenciaCargoModel.manual_id == row.id)
        competencias = [CompetenciaCargo(id=c.id, manual_id=c.manual_id, competencia_id=c.competencia_id, nivel_dominio=NivelDominioRequerido(c.nivel_dominio)) for c in (await self._s.execute(cq)).scalars().all()]

        rq = select(RequisitoCargoModel).where(RequisitoCargoModel.manual_id == row.id)
        req_row = (await self._s.execute(rq)).scalars().first()
        requisito = None
        if req_row:
            eq_q = select(EquivalenciaRequisitoModel).where(EquivalenciaRequisitoModel.manual_id == row.id)
            equivs = [Equivalencia(id=e.id, manual_id=e.manual_id, descripcion=e.descripcion, meses_experiencia=e.meses_experiencia, tipo_experiencia=TipoExperienciaReq(e.tipo_experiencia), nivel_educativo_equivalente_id=e.nivel_educativo_equivalente_id) for e in (await self._s.execute(eq_q)).scalars().all()]
            requisito = RequisitoCargo(
                id=req_row.id, manual_id=req_row.manual_id,
                nivel_educativo_minimo_id=req_row.nivel_educativo_minimo_id,
                areas_conocimiento=req_row.areas_conocimiento,
                experiencia_minima_meses=req_row.experiencia_minima_meses,
                tipo_experiencia=TipoExperienciaReq(req_row.tipo_experiencia),
                equivalencias=equivs,
            )

        acto = None
        if row.acto_tipo:
            acto = ActoAdministrativo(tipo=row.acto_tipo, numero=row.acto_numero, fecha=row.acto_fecha)

        return ManualFunciones(
            id=row.id, tenant_id=row.tenant_id, cargo_id=row.cargo_id,
            version=row.version, proposito=row.proposito,
            funciones_esenciales=funciones, contribuciones=row.contribuciones,
            conocimientos_basicos=row.conocimientos_basicos,
            conocimientos_esenciales=row.conocimientos_esenciales,
            competencias=competencias, requisito=requisito,
            codigo_dafp=row.codigo_dafp, denominacion_dafp=row.denominacion_dafp,
            grado=row.grado, nivel_jerarquico=row.nivel_jerarquico,
            acto_administrativo=acto, vigencia_desde=row.vigencia_desde,
            es_borrador=row.es_borrador,
        )
