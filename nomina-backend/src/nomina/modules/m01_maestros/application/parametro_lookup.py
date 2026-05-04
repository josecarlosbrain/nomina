"""M01 — ParametroLookup (BR-M01-05 + LEGAL-04)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import UUID


class ParametroLookup:
    def __init__(self, repo):
        self.repo = repo

    async def obtener_valor(self, codigo: str, fecha: date,
                             tenant_id: Optional[UUID]) -> Decimal:
        p = await self.repo.find(codigo, fecha, tenant_id)
        if p is None:
            raise LookupError(f"Parámetro {codigo} no encontrado en {fecha}")
        return p.valor
