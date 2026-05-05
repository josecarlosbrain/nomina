"""Manuales de Funciones — application service."""
from __future__ import annotations

from datetime import date
from typing import Optional
from uuid import UUID, uuid4

from ..domain.entities import (
    ActoAdministrativo, CompetenciaCargo, DiffManual, Equivalencia,
    FuncionCargo, ManualFunciones, NivelDominioRequerido,
    RequisitoCargo, TipoExperienciaReq, comparar_manuales,
)
from ..infrastructure.repository import ManualRepository


class ManualFuncionesService:
    def __init__(self, repo: ManualRepository, tenant_id: UUID):
        self._repo = repo
        self._tid = tenant_id

    async def crear_manual(self, cargo_id: UUID, data: dict) -> ManualFunciones:
        version = await self._repo.next_version(cargo_id)
        funciones = [
            FuncionCargo(id=uuid4(), manual_id=uuid4(), descripcion=f["descripcion"], orden=f["orden"])
            for f in data.pop("funciones_esenciales", [])
        ]
        manual = ManualFunciones(
            id=uuid4(), tenant_id=self._tid, cargo_id=cargo_id,
            version=version, funciones_esenciales=funciones, **data,
        )
        for f in manual.funciones_esenciales:
            f.manual_id = manual.id
        return await self._repo.save(manual)

    async def obtener_vigente(self, cargo_id: UUID) -> Optional[ManualFunciones]:
        return await self._repo.obtener_vigente(cargo_id)

    async def listar_versiones(self, cargo_id: UUID) -> list[ManualFunciones]:
        return await self._repo.listar_versiones(cargo_id)

    async def asignar_competencias(
        self, manual_id: UUID, competencias_data: list[dict],
    ) -> ManualFunciones:
        manual = await self._repo.get(manual_id)
        if not manual:
            raise ValueError("Manual no encontrado")
        manual.competencias = [
            CompetenciaCargo(
                id=uuid4(), manual_id=manual_id,
                competencia_id=c["competencia_id"],
                nivel_dominio=NivelDominioRequerido(c["nivel_dominio"]),
            )
            for c in competencias_data
        ]
        return await self._repo.update(manual)

    async def definir_requisitos(
        self, manual_id: UUID, requisito_data: dict, equivalencias_data: list[dict] | None = None,
    ) -> ManualFunciones:
        manual = await self._repo.get(manual_id)
        if not manual:
            raise ValueError("Manual no encontrado")
        equivs = []
        if equivalencias_data:
            equivs = [
                Equivalencia(
                    id=uuid4(), manual_id=manual_id,
                    descripcion=e["descripcion"],
                    meses_experiencia=e["meses_experiencia"],
                    tipo_experiencia=TipoExperienciaReq(e["tipo_experiencia"]),
                    nivel_educativo_equivalente_id=e["nivel_educativo_equivalente_id"],
                )
                for e in equivalencias_data
            ]
        manual.requisito = RequisitoCargo(
            id=uuid4(), manual_id=manual_id,
            nivel_educativo_minimo_id=requisito_data["nivel_educativo_minimo_id"],
            areas_conocimiento=requisito_data.get("areas_conocimiento", []),
            experiencia_minima_meses=requisito_data.get("experiencia_minima_meses", 0),
            tipo_experiencia=TipoExperienciaReq(requisito_data.get("tipo_experiencia", "cualquiera")),
            equivalencias=equivs,
        )
        return await self._repo.update(manual)

    async def publicar(
        self, manual_id: UUID, *, es_sector_publico: bool,
        acto_tipo: Optional[str] = None, acto_numero: Optional[str] = None,
        acto_fecha: Optional[date] = None,
    ) -> ManualFunciones:
        manual = await self._repo.get(manual_id)
        if not manual:
            raise ValueError("Manual no encontrado")
        acto = None
        if acto_tipo and acto_numero and acto_fecha:
            acto = ActoAdministrativo(tipo=acto_tipo, numero=acto_numero, fecha=acto_fecha)
        manual.publicar(es_sector_publico=es_sector_publico, acto=acto)
        return await self._repo.update(manual)

    async def comparar_versiones(self, version_a_id: UUID, version_b_id: UUID) -> DiffManual:
        a = await self._repo.get(version_a_id)
        b = await self._repo.get(version_b_id)
        if not a or not b:
            raise ValueError("Una o ambas versiones no encontradas")
        return comparar_manuales(a, b)

    async def eliminar_borrador(self, manual_id: UUID) -> bool:
        return await self._repo.delete_borrador(manual_id)
