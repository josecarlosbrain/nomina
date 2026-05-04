"""M10 — Servicio de cupo, aplicación y suspensión automática de libranzas.

Reglas:
- RF-10.1 tope 50% del neto tras deducciones de ley
- RF-10.2 cálculo de cupo en tiempo real
- RF-10.3 suspensión automática de la más RECIENTE
- RF-10.4 no sobre auxilio de incapacidad
- RF-10.5 no sobre prestaciones sociales
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable

from ...m02_motor.domain.arithmetic import round_ceiling_peso, to_decimal
from ..domain.libranza import (
    CupoInsuficienteError,
    EstadoLibranza,
    Libranza,
)


TOPE_NETO = Decimal("0.50")


@dataclass
class AplicacionLibranza:
    libranza_id: object
    numero_operadora: str
    codigo_runeol: str
    operadora_nombre: str
    cuenta_bancaria: str
    monto_aplicado: Decimal
    cuota_numero: int
    motivo: str = ""  # "" si se aplicó, o "SUSPENDIDA", "NO_APLICA_PRESTACION", etc.


@dataclass
class PlanLibranzas:
    salario_neto_antes: Decimal
    total_descontado: Decimal
    neto_final: Decimal
    aplicaciones: list[AplicacionLibranza]
    suspendidas: list[object]  # ids de libranzas suspendidas automáticamente


class LibranzaService:
    def calcular_cupo_disponible(
        self,
        salario_neto_pre_libranzas: Decimal | float | int,
        libranzas_activas: Iterable[Libranza],
    ) -> Decimal:
        """RF-10.2: cupo = 50%·neto − suma(cuotas activas)."""
        neto = to_decimal(salario_neto_pre_libranzas)
        tope = round_ceiling_peso(neto * TOPE_NETO)
        consumido = sum(
            (l.valor_cuota for l in libranzas_activas if l.estado == EstadoLibranza.ACTIVA),
            start=Decimal("0"),
        )
        return max(Decimal("0"), tope - consumido)

    def validar_nueva_libranza(
        self,
        nueva_cuota: Decimal | float | int,
        salario_neto_pre_libranzas: Decimal | float | int,
        libranzas_activas: Iterable[Libranza],
    ) -> None:
        """RF-10.1: valida que la nueva cuota no deje al empleado <50%."""
        cupo = self.calcular_cupo_disponible(
            salario_neto_pre_libranzas, libranzas_activas
        )
        if to_decimal(nueva_cuota) > cupo:
            raise CupoInsuficienteError(
                f"cuota {nueva_cuota} > cupo disponible {cupo}"
            )

    def aplicar_periodo(
        self,
        salario_neto_pre_libranzas: Decimal | float | int,
        libranzas: Iterable[Libranza],
        *,
        es_prestacion: bool = False,
        es_auxilio_incapacidad: bool = False,
    ) -> PlanLibranzas:
        """Aplica libranzas al período respetando tope 50% y RF-10.3 suspensión.

        Si es prestación o auxilio de incapacidad, no se descuenta nada (RF-10.4/10.5).
        """
        neto = to_decimal(salario_neto_pre_libranzas)
        aplicaciones: list[AplicacionLibranza] = []
        suspendidas: list[object] = []

        if es_prestacion or es_auxilio_incapacidad:
            motivo = "NO_APLICA_PRESTACION" if es_prestacion else "NO_APLICA_INCAPACIDAD"
            for l in libranzas:
                if l.estado != EstadoLibranza.ACTIVA:
                    continue
                aplicaciones.append(
                    AplicacionLibranza(
                        libranza_id=l.id,
                        numero_operadora=l.numero_operadora,
                        codigo_runeol=l.codigo_runeol,
                        operadora_nombre=l.operadora_nombre,
                        cuenta_bancaria=l.cuenta_bancaria,
                        monto_aplicado=Decimal("0"),
                        cuota_numero=l.cuotas_pagadas + 1,
                        motivo=motivo,
                    )
                )
            return PlanLibranzas(
                salario_neto_antes=neto,
                total_descontado=Decimal("0"),
                neto_final=neto,
                aplicaciones=aplicaciones,
                suspendidas=[],
            )

        # Ordenar ACTIVAS por fecha_registro ASC (las más antiguas tienen precedencia)
        activas = sorted(
            [l for l in libranzas if l.estado == EstadoLibranza.ACTIVA],
            key=lambda l: l.fecha_registro,
        )
        tope = round_ceiling_peso(neto * TOPE_NETO)
        descontado = Decimal("0")

        for l in activas:
            if descontado + l.valor_cuota <= tope:
                aplicaciones.append(
                    AplicacionLibranza(
                        libranza_id=l.id,
                        numero_operadora=l.numero_operadora,
                        codigo_runeol=l.codigo_runeol,
                        operadora_nombre=l.operadora_nombre,
                        cuenta_bancaria=l.cuenta_bancaria,
                        monto_aplicado=l.valor_cuota,
                        cuota_numero=l.cuotas_pagadas + 1,
                    )
                )
                descontado += l.valor_cuota
            else:
                # RF-10.3 suspensión automática de la más reciente
                l.suspender()
                suspendidas.append(l.id)
                aplicaciones.append(
                    AplicacionLibranza(
                        libranza_id=l.id,
                        numero_operadora=l.numero_operadora,
                        codigo_runeol=l.codigo_runeol,
                        operadora_nombre=l.operadora_nombre,
                        cuenta_bancaria=l.cuenta_bancaria,
                        monto_aplicado=Decimal("0"),
                        cuota_numero=l.cuotas_pagadas + 1,
                        motivo="SUSPENDIDA_POR_CUPO",
                    )
                )

        return PlanLibranzas(
            salario_neto_antes=neto,
            total_descontado=descontado,
            neto_final=neto - descontado,
            aplicaciones=aplicaciones,
            suspendidas=suspendidas,
        )

    def generar_reporte_operadoras(
        self,
        plan: PlanLibranzas,
    ) -> dict[str, list[dict]]:
        """RF-10.6: reporte por operadora agrupando por codigo_runeol."""
        out: dict[str, list[dict]] = {}
        for ap in plan.aplicaciones:
            if ap.monto_aplicado == Decimal("0"):
                continue
            out.setdefault(ap.codigo_runeol, []).append(
                {
                    "numero_libranza": ap.numero_operadora,
                    "operadora": ap.operadora_nombre,
                    "cuenta_bancaria": ap.cuenta_bancaria,
                    "monto": ap.monto_aplicado,
                    "cuota_numero": ap.cuota_numero,
                }
            )
        return out
