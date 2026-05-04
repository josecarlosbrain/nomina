"""M07 — SustitucionService.

Reglas ley 100/93 art. 47 (mod. Ley 797/2003), art. 74; sentencia C-1035/2008.
Reutiliza LEGAL-09 (salud 12% pensionado) y LEGAL-10 (mesada 14).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Iterable

from ...m02_motor.domain.arithmetic import round_ceiling_peso, to_decimal
from ...m13_pila.domain.tarifas import TARIFA_SALUD_PENSIONADO
from ..domain.beneficiario import Beneficiario, TipoBeneficiario
from ..domain.exceptions import SustitucionSinBeneficiariosError

CONVIVENCIA_MIN_ANIOS = 5  # causante pensionado
LIMITE_HIJO_ESTUDIANTE = 25
MAYORIA_EDAD = 18
FECHA_CORTE_MESADA_14 = date(2011, 7, 31)
LIMITE_MESADA_14_SMLMV = 3


@dataclass
class Asignacion:
    beneficiario: Beneficiario
    monto: Decimal
    proporcion: Decimal


@dataclass
class RepartoSustitucion:
    mesada: Decimal
    asignaciones: list[Asignacion] = field(default_factory=list)


class SustitucionService:
    # ----- Elegibilidad -----
    def es_elegible(self, b: Beneficiario, causante_pensionado: bool) -> bool:
        if b.tipo in (TipoBeneficiario.CONYUGE, TipoBeneficiario.COMPANERO):
            if causante_pensionado and b.convivencia_anios < CONVIVENCIA_MIN_ANIOS:
                return False
            return True
        if b.tipo == TipoBeneficiario.HIJO:
            if b.invalidez:
                return True
            edad = b.edad()
            if edad < MAYORIA_EDAD:
                return True
            if MAYORIA_EDAD <= edad <= LIMITE_HIJO_ESTUDIANTE and b.estudiando:
                return True
            return False
        # PADRE / HERMANO_INVALIDO: dependencia económica; en MVP se confía en flag
        return True

    # ----- Reparto -----
    def calcular_reparto(
        self,
        mesada: Decimal,
        beneficiarios: Iterable[Beneficiario],
        causante_pensionado: bool,
    ) -> RepartoSustitucion:
        mesada_d = to_decimal(mesada)
        elegibles = [b for b in beneficiarios if self.es_elegible(b, causante_pensionado)]
        if not elegibles:
            raise SustitucionSinBeneficiariosError("no hay beneficiarios elegibles")

        # Concurrencia cónyuge + compañero(a): proporcional a tiempo convivencia (C-1035/08)
        conyuges_y_comp = [
            b for b in elegibles
            if b.tipo in (TipoBeneficiario.CONYUGE, TipoBeneficiario.COMPANERO)
        ]
        otros = [b for b in elegibles if b not in conyuges_y_comp]

        reparto = RepartoSustitucion(mesada=mesada_d)

        if conyuges_y_comp and otros:
            # 50% al grupo cónyuge/compañero, 50% al grupo hijos/otros (Ley 100 art.47)
            mitad_cy = (mesada_d / 2).quantize(Decimal("1"))
            mitad_otros = mesada_d - mitad_cy
            self._repartir_conyuges(reparto, conyuges_y_comp, mitad_cy)
            self._repartir_equitativo(reparto, otros, mitad_otros)
        elif conyuges_y_comp:
            self._repartir_conyuges(reparto, conyuges_y_comp, mesada_d)
        else:
            self._repartir_equitativo(reparto, otros, mesada_d)

        # Sentinel: suma = mesada (ajuste de residuo al último)
        total = sum((a.monto for a in reparto.asignaciones), Decimal("0"))
        diff = mesada_d - total
        if diff != 0 and reparto.asignaciones:
            reparto.asignaciones[-1].monto += diff

        return reparto

    def _repartir_conyuges(
        self, reparto: RepartoSustitucion, grupo: list[Beneficiario], total: Decimal
    ) -> None:
        if len(grupo) == 1:
            reparto.asignaciones.append(
                Asignacion(grupo[0], total, Decimal("1"))
            )
            return
        total_dias = sum(b.tiempo_convivencia_dias for b in grupo)
        if total_dias == 0:
            # Reparto equitativo fallback (in dubio pro operario: no penalizar)
            self._repartir_equitativo(reparto, grupo, total)
            return
        for b in grupo:
            prop = Decimal(b.tiempo_convivencia_dias) / Decimal(total_dias)
            monto = (total * prop).quantize(Decimal("1"))
            reparto.asignaciones.append(Asignacion(b, monto, prop))

    def _repartir_equitativo(
        self, reparto: RepartoSustitucion, grupo: list[Beneficiario], total: Decimal
    ) -> None:
        n = len(grupo)
        if n == 0:
            return
        cuota = (total / n).quantize(Decimal("1"))
        prop = Decimal("1") / Decimal(n)
        for b in grupo:
            reparto.asignaciones.append(Asignacion(b, cuota, prop))

    # ----- LEGAL-09 -----
    def calcular_aporte_salud(self, asignacion: Asignacion) -> Decimal:
        return round_ceiling_peso(asignacion.monto * TARIFA_SALUD_PENSIONADO)

    # ----- LEGAL-10 -----
    def aplica_mesada_14(
        self,
        regimen: str,
        fecha_reconocimiento: date,
        mesada: Decimal,
        smlmv: Decimal,
    ) -> bool:
        if regimen != "RPM":
            return False
        if fecha_reconocimiento > FECHA_CORTE_MESADA_14:
            return False
        if to_decimal(mesada) > to_decimal(smlmv) * LIMITE_MESADA_14_SMLMV:
            return False
        return True
