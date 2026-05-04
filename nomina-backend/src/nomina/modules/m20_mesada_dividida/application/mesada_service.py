"""M20 — Servicio de división de mesada pensional."""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Iterable
from uuid import UUID, uuid4

from ..domain.mesada import (
    Beneficiario,
    CuotaMesada,
    MesadaInvalidaError,
    PagoMesada,
    TipoBeneficiario,
    TipoMesada,
)


def _r(d: Decimal) -> Decimal:
    return d.quantize(Decimal("1"), rounding=ROUND_HALF_UP)


class MesadaService:
    def dividir_compartida(
        self,
        tenant_id: UUID,
        periodo: str,
        titular_doc: str,
        titular_nombre: str,
        valor_total: Decimal,
        pct_empleador: Decimal,  # 0..1
    ) -> PagoMesada:
        if not (Decimal("0") < pct_empleador <= Decimal("1")):
            raise MesadaInvalidaError("pct_empleador fuera de rango")
        v_emp = _r(valor_total * pct_empleador)
        v_fondo = valor_total - v_emp
        return PagoMesada(
            id=uuid4(), tenant_id=tenant_id, periodo=periodo,
            tipo=TipoMesada.COMPARTIDA, valor_total=valor_total,
            cuotas=[
                CuotaMesada(titular_doc, titular_nombre, v_emp, "EMPLEADOR"),
                CuotaMesada(titular_doc, titular_nombre, v_fondo, "FONDO"),
            ],
        )

    def dividir_sustitucion(
        self,
        tenant_id: UUID,
        periodo: str,
        valor_total: Decimal,
        beneficiarios: Iterable[Beneficiario],
    ) -> PagoMesada:
        benefs = [b for b in beneficiarios if b.vigente]
        if not benefs:
            raise MesadaInvalidaError("sin beneficiarios vigentes")

        # Reglas art. 47 Ley 100 / Ley 797:
        # - Si hay cónyuge + hijos: 50% cónyuge, 50% dividido entre hijos.
        # - Solo cónyuge: 100%.
        # - Solo hijos: 100% dividido en partes iguales.
        # - Solo padres (si no hay cónyuge ni hijos): 100% dividido iguales.
        conyuges = [b for b in benefs if b.tipo == TipoBeneficiario.CONYUGE]
        hijos = [
            b for b in benefs
            if b.tipo in (TipoBeneficiario.HIJO_MENOR, TipoBeneficiario.HIJO_INVALIDO,
                          TipoBeneficiario.HIJO_ESTUDIANTE)
        ]
        padres = [b for b in benefs if b.tipo == TipoBeneficiario.PADRES]

        cuotas: list[CuotaMesada] = []
        if conyuges and hijos:
            # 50% cónyuge (dividido entre cónyuges si hay concurrencia, art. 13 Ley 797)
            parte_con = valor_total * Decimal("0.5")
            parte_h = valor_total * Decimal("0.5")
            por_con = _r(parte_con / len(conyuges))
            por_h = _r(parte_h / len(hijos))
            for c in conyuges:
                cuotas.append(CuotaMesada(c.documento, c.nombre, por_con, "SUSTITUCION"))
            for h in hijos:
                cuotas.append(CuotaMesada(h.documento, h.nombre, por_h, "SUSTITUCION"))
        elif conyuges:
            por = _r(valor_total / len(conyuges))
            for c in conyuges:
                cuotas.append(CuotaMesada(c.documento, c.nombre, por, "SUSTITUCION"))
        elif hijos:
            por = _r(valor_total / len(hijos))
            for h in hijos:
                cuotas.append(CuotaMesada(h.documento, h.nombre, por, "SUSTITUCION"))
        elif padres:
            por = _r(valor_total / len(padres))
            for p in padres:
                cuotas.append(CuotaMesada(p.documento, p.nombre, por, "SUSTITUCION"))
        else:
            raise MesadaInvalidaError("sin beneficiarios elegibles")

        # Ajuste por redondeo: la última cuota absorbe la diferencia
        diff = valor_total - sum((c.valor for c in cuotas), start=Decimal("0"))
        if diff != 0 and cuotas:
            cuotas[-1] = CuotaMesada(
                cuotas[-1].beneficiario_documento,
                cuotas[-1].beneficiario_nombre,
                cuotas[-1].valor + diff,
                cuotas[-1].parte,
            )

        return PagoMesada(
            id=uuid4(), tenant_id=tenant_id, periodo=periodo,
            tipo=TipoMesada.SUSTITUCION, valor_total=valor_total, cuotas=cuotas,
        )
