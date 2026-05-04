"""M19 — Servicio de Conciliación."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Iterable
from uuid import UUID, uuid4

from ..domain.conciliacion import (
    TOLERANCIA_PESOS,
    Conciliacion,
    ConciliacionError,
    EstadoConciliacion,
    PartidaConciliatoria,
    SaldoLiquidado,
)


class ConciliacionService:
    def iniciar(self, tenant_id: UUID, periodo_id: UUID, fecha_cierre: date) -> Conciliacion:
        return Conciliacion(
            id=uuid4(), tenant_id=tenant_id, periodo_id=periodo_id,
            fecha_cierre=fecha_cierre,
        )

    def conciliar_saldos(
        self, conc: Conciliacion, saldos: Iterable[SaldoLiquidado]
    ) -> None:
        if conc.estado != EstadoConciliacion.ABIERTA:
            raise ConciliacionError("conciliación no ABIERTA")
        conc.saldos = list(saldos)
        partidas: list[PartidaConciliatoria] = []
        for s in conc.saldos:
            diff_np = s.valor_nomina - s.valor_pila
            if abs(diff_np) > TOLERANCIA_PESOS:
                partidas.append(PartidaConciliatoria(
                    id=uuid4(),
                    concepto=f"Diferencia nómina vs PILA {s.operador}",
                    operador=s.operador, tipo=s.tipo,
                    valor=diff_np, origen="NOMINA_VS_PILA",
                ))
            diff_pe = s.valor_pila - s.valor_extracto
            if abs(diff_pe) > TOLERANCIA_PESOS:
                partidas.append(PartidaConciliatoria(
                    id=uuid4(),
                    concepto=f"Diferencia PILA vs extracto {s.operador}",
                    operador=s.operador, tipo=s.tipo,
                    valor=diff_pe, origen="PILA_VS_EXTRACTO",
                ))
        conc.partidas = partidas
        conc.estado = (
            EstadoConciliacion.CUADRADA if not partidas
            else EstadoConciliacion.CON_DIFERENCIAS
        )

    def resolver_partida(self, conc: Conciliacion, partida_id: UUID) -> None:
        for p in conc.partidas:
            if p.id == partida_id:
                p.resuelta = True
                return
        raise ConciliacionError("partida no encontrada")

    def total_diferencias(self, conc: Conciliacion) -> Decimal:
        return sum((abs(p.valor) for p in conc.partidas), start=Decimal("0"))
