"""Situaciones Administrativas — application service."""
from __future__ import annotations

from datetime import date
from typing import Optional
from uuid import UUID, uuid4

from ..domain.entities import (
    AlertaVencimiento,
    DuracionExcedidaError,
    EstadoSituacion,
    ImpactoNominaDetalle,
    SituacionAdministrativa,
    SolapamientoError,
    TipoSituacion,
    TransicionInvalidaError,
)
from ..infrastructure.repository import SituacionRepository


class SituacionAdminService:
    def __init__(self, repo: SituacionRepository, tenant_id: UUID):
        self._repo = repo
        self._tenant_id = tenant_id

    async def crear(
        self,
        vinculacion_id: UUID,
        tipo: TipoSituacion,
        fecha_inicio: date,
        fecha_fin: Optional[date],
        acto_administrativo: Optional[str] = None,
        motivo: Optional[str] = None,
        decreto_ref: Optional[str] = None,
        *,
        es_sector_publico: bool = True,
    ) -> SituacionAdministrativa:
        # Check solapamiento
        solapadas = await self._repo.buscar_solapamiento(vinculacion_id, fecha_inicio, fecha_fin)
        if solapadas:
            raise SolapamientoError(
                f"Solapamiento con situación(es) existente(s): "
                f"{', '.join(str(s.id) for s in solapadas)}"
            )

        entity = SituacionAdministrativa(
            id=uuid4(), tenant_id=self._tenant_id, vinculacion_id=vinculacion_id,
            tipo=tipo, fecha_inicio=fecha_inicio, fecha_fin=fecha_fin,
            acto_administrativo=acto_administrativo, motivo=motivo,
            decreto_ref=decreto_ref,
        )

        # Validar duracion Decreto 1083/2015
        entity.validar_duracion_decreto(es_sector_publico=es_sector_publico)

        return await self._repo.save(entity)

    async def cambiar_estado(
        self, situacion_id: UUID, nuevo_estado: EstadoSituacion, motivo: Optional[str] = None,
    ) -> SituacionAdministrativa:
        entity = await self._repo.get(situacion_id)
        if not entity:
            raise ValueError("Situación no encontrada")
        entity.cambiar_estado(nuevo_estado)
        if motivo:
            entity.motivo = motivo
        return await self._repo.update(entity)

    async def listar_por_empleado(
        self,
        vinculacion_id: UUID,
        tipo: Optional[TipoSituacion] = None,
        estado: Optional[EstadoSituacion] = None,
    ) -> list[SituacionAdministrativa]:
        return await self._repo.listar_por_empleado(vinculacion_id, tipo, estado)

    async def listar_activas(self) -> list[SituacionAdministrativa]:
        return await self._repo.listar_activas()

    async def obtener_alertas_vencimiento(self, dias: int = 15) -> list[AlertaVencimiento]:
        proximas = await self._repo.proximas_a_vencer(dias)
        hoy = date.today()
        return [
            AlertaVencimiento(
                situacion_id=s.id,
                vinculacion_id=s.vinculacion_id,
                tipo=s.tipo,
                fecha_fin=s.fecha_fin,
                dias_restantes=(s.fecha_fin - hoy).days,
            )
            for s in proximas
            if s.fecha_fin is not None
        ]

    async def calcular_impacto_nomina(
        self, situacion_id: UUID,
    ) -> ImpactoNominaDetalle:
        entity = await self._repo.get(situacion_id)
        if not entity:
            raise ValueError("Situación no encontrada")
        return ImpactoNominaDetalle(
            tipo_impacto=entity.impacto_nomina,
            dias_afectados=entity.dias,
            situacion_id=entity.id,
            tipo_situacion=entity.tipo,
        )

    async def obtener_vista_unificada(
        self, vinculacion_id: UUID,
    ) -> list[SituacionAdministrativa]:
        """Returns all situaciones including encargos from M03 mapped as type ENCARGO."""
        situaciones = await self._repo.listar_por_empleado(vinculacion_id)
        # M03 encargos and M08 vacaciones would be loaded here as read-only entries
        # Stub: full integration in later sprints
        return situaciones
