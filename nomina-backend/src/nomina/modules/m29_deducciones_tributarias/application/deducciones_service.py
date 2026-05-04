"""M29 — Servicio: aplicación de topes del art. 387/336/126 ET."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable

from ..domain.deducciones import (
    SolicitudDeduccion,
    TipoDeduccion,
    TOPE_DEPENDIENTES_PCT,
    TOPE_DEPENDIENTES_UVT_MES,
    TOPE_INTERES_VIVIENDA_UVT_ANO,
    TOPE_PCT_INGRESO,
    TOPE_SALUD_PREPAGADA_UVT_MES,
    UVT_TOPE_ANUAL,
)


@dataclass
class BaseCalculoRetencion:
    ingreso_bruto_mensual: Decimal
    uvt_valor: Decimal  # valor UVT del año


@dataclass
class DeduccionesAplicables:
    dependientes: Decimal
    intereses_vivienda: Decimal
    salud_prepagada: Decimal
    afc: Decimal
    pension_voluntaria: Decimal
    total: Decimal
    tope_general_aplicado: bool


class DeduccionesTributariasService:
    def calcular_aplicables(
        self,
        base: BaseCalculoRetencion,
        solicitudes: Iterable[SolicitudDeduccion],
    ) -> DeduccionesAplicables:
        ingreso = base.ingreso_bruto_mensual
        uvt = base.uvt_valor

        dep = Decimal("0")
        int_viv = Decimal("0")
        salud = Decimal("0")
        afc = Decimal("0")
        pv = Decimal("0")

        for s in solicitudes:
            if s.estado.value not in ("APROBADA", "VIGENTE"):
                continue
            v = s.valor_mensual
            if s.tipo == TipoDeduccion.DEPENDIENTES:
                # min(10% ingreso, 32 UVT/mes)
                tope1 = ingreso * TOPE_DEPENDIENTES_PCT
                tope2 = TOPE_DEPENDIENTES_UVT_MES * uvt
                dep = min(v, tope1, tope2)
            elif s.tipo == TipoDeduccion.INTERES_VIVIENDA:
                tope_mes = (TOPE_INTERES_VIVIENDA_UVT_ANO * uvt) / Decimal("12")
                int_viv = min(v, tope_mes)
            elif s.tipo == TipoDeduccion.SALUD_PREPAGADA:
                tope_mes = TOPE_SALUD_PREPAGADA_UVT_MES * uvt
                salud = min(v, tope_mes)
            elif s.tipo == TipoDeduccion.AFC:
                afc += v
            elif s.tipo == TipoDeduccion.PENSION_VOLUNTARIA:
                pv += v

        subtotal = dep + int_viv + salud + afc + pv

        # Tope general art. 336: 40% ingreso, max 1340 UVT/año (≈ 111.67 UVT/mes)
        tope_40 = ingreso * TOPE_PCT_INGRESO
        tope_uvt_mes = (UVT_TOPE_ANUAL * uvt) / Decimal("12")
        tope_gral = min(tope_40, tope_uvt_mes)

        total = subtotal
        aplicado = False
        if subtotal > tope_gral:
            # proporcionalmente ajustar AFC y pensión voluntaria primero
            exceso = subtotal - tope_gral
            reducible = afc + pv
            if reducible >= exceso:
                factor = (reducible - exceso) / reducible if reducible > 0 else Decimal("0")
                afc = afc * factor
                pv = pv * factor
            else:
                afc = Decimal("0")
                pv = Decimal("0")
                # si aún excede, recortar salud prepagada
                restante = exceso - reducible
                salud = max(Decimal("0"), salud - restante)
            total = dep + int_viv + salud + afc + pv
            aplicado = True

        return DeduccionesAplicables(
            dependientes=dep,
            intereses_vivienda=int_viv,
            salud_prepagada=salud,
            afc=afc,
            pension_voluntaria=pv,
            total=total,
            tope_general_aplicado=aplicado,
        )
