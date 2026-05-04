"""M01 — VinculacionService."""
from __future__ import annotations

from datetime import date
from uuid import UUID, uuid4

from ..domain.entities import RegimenPensional, Vinculacion, VinculacionEstado
from ..domain.exceptions import (
    CargoNoVigenteError,
    CargoVigenciaInvalidError,
    VinculacionActivaExistenteError,
)


class VinculacionService:
    def __init__(self, vin_repo, cargo_repo, parametro_lookup):
        self.vin_repo = vin_repo
        self.cargo_repo = cargo_repo
        self.parametro_lookup = parametro_lookup

    async def crear(self, *, tenant_id: UUID, persona_id: UUID, cargo_codigo: str,
                    tipo_nomina_id: UUID, fecha_ingreso: date,
                    regimen_pensional: RegimenPensional, afp_codigo: str,
                    eps_codigo: str, cuenta_bancaria: str, banco_codigo: str) -> Vinculacion:
        activa = await self.vin_repo.find_activa_by_persona(tenant_id, persona_id)
        if activa is not None:
            raise VinculacionActivaExistenteError(
                f"Persona {persona_id} ya tiene vinculación activa"
            )

        cargo = await self.cargo_repo.find_vigente(tenant_id, cargo_codigo, fecha_ingreso)
        if cargo is None:
            raise CargoNoVigenteError(
                f"Cargo {cargo_codigo} no vigente en {fecha_ingreso}"
            )

        smlmv = await self.parametro_lookup.obtener_valor("SMLMV", fecha_ingreso, tenant_id)
        if cargo.asignacion_basica < smlmv:
            raise CargoVigenciaInvalidError(
                f"Asignación básica {cargo.asignacion_basica} < SMLMV {smlmv}"
            )

        v = Vinculacion(
            id=uuid4(),
            tenant_id=tenant_id,
            persona_id=persona_id,
            cargo_id=cargo.id,
            tipo_nomina_id=tipo_nomina_id,
            fecha_ingreso=fecha_ingreso,
            regimen_pensional=regimen_pensional,
            afp_codigo=afp_codigo,
            eps_codigo=eps_codigo,
            cuenta_bancaria=cuenta_bancaria,
            banco_codigo=banco_codigo,
        )
        v.activate()
        await self.vin_repo.save(v)
        return v
