"""M01 — SMLMVChecker (BR-M01-01 / LEGAL-05): solo alerta, no modifica."""
from __future__ import annotations

from decimal import Decimal
from uuid import UUID


class SMLMVChecker:
    def __init__(self, cargo_repo):
        self.cargo_repo = cargo_repo

    async def cargos_bajo_smlmv(self, tenant_id: UUID, nuevo_smlmv: Decimal):
        cargos = await self.cargo_repo.list_vigentes_tenant(tenant_id)
        return [c for c in cargos if c.asignacion_basica < nuevo_smlmv]
