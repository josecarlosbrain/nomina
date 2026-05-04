"""M01 — CargoService."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID, uuid4

from ..domain.entities import Cargo
from ..domain.exceptions import CargoVigenciaInvalidError


class CargoService:
    def __init__(self, repo):
        self.repo = repo

    async def nueva_vigencia(self, *, tenant_id: UUID, codigo: str,
                              nueva_ab: Decimal, vigencia_desde: date) -> Cargo:
        actual = await self.repo.find_vigente(tenant_id, codigo, vigencia_desde)
        if actual is None:
            # Buscar el último vigente sin filtro de fecha para validar orden
            posibles = await self.repo.list_vigentes_tenant(tenant_id)
            actual_codigo = [c for c in posibles if c.codigo == codigo]
            if actual_codigo:
                ultimo = actual_codigo[0]
                if vigencia_desde <= ultimo.vigencia_desde:
                    raise CargoVigenciaInvalidError(
                        f"vigencia_desde {vigencia_desde} debe ser posterior a {ultimo.vigencia_desde}"
                    )
            raise CargoVigenciaInvalidError(
                f"No hay cargo vigente {codigo} en {vigencia_desde}"
            )

        if vigencia_desde <= actual.vigencia_desde:
            raise CargoVigenciaInvalidError(
                f"vigencia_desde {vigencia_desde} debe ser posterior a la actual {actual.vigencia_desde}"
            )

        actual.cerrar(vigencia_desde)

        nuevo = Cargo(
            id=uuid4(),
            tenant_id=tenant_id,
            codigo=codigo,
            denominacion=actual.denominacion,
            nivel=actual.nivel,
            grado_salarial=actual.grado_salarial,
            asignacion_basica=nueva_ab,
            clase_riesgo_arl=actual.clase_riesgo_arl,
            vigencia_desde=vigencia_desde,
            vigencia_hasta=None,
        )
        await self.repo.save(nuevo)
        return nuevo
