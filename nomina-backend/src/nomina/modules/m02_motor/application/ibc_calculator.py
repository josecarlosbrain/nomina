"""M02 — IBC calculator (CRIT-02 + LEGAL-01/02/03).

Todos los valores se inyectan desde parametro_normativo via set_params().
"""
from __future__ import annotations

from decimal import Decimal

from ..domain.arithmetic import round_ceiling_peso
from ..domain.contexto import ContextoEvaluacion

# Defaults (sobreescritos por set_params desde DB)
_params = {
    "CAP_IBC_SMLMV": Decimal("25"),
    "PISO_IBC_SMLMV": Decimal("1"),
    "FACTOR_SALARIO_INTEGRAL": Decimal("0.70"),
    "UMBRAL_PARAFISCAL_SMLMV": Decimal("10"),
    "AUX_TRANSPORTE_LIMITE_SMLMV": Decimal("2"),
}

# Exports para compatibilidad con código existente
CAP_IBC_SMLMV = 25
INTEGRAL_FACTOR = Decimal("0.70")
PARAFISCAL_LIMIT_SMLMV = 10
AUX_TRANSPORTE_LIMIT_SMLMV = 2


def set_params(params: dict[str, Decimal]) -> None:
    """Inyectar parámetros desde parametro_normativo al inicio de pre-nómina."""
    global CAP_IBC_SMLMV, INTEGRAL_FACTOR, PARAFISCAL_LIMIT_SMLMV, AUX_TRANSPORTE_LIMIT_SMLMV
    _params.update(params)
    CAP_IBC_SMLMV = int(_params["CAP_IBC_SMLMV"])
    INTEGRAL_FACTOR = _params["FACTOR_SALARIO_INTEGRAL"]
    PARAFISCAL_LIMIT_SMLMV = int(_params["UMBRAL_PARAFISCAL_SMLMV"])
    AUX_TRANSPORTE_LIMIT_SMLMV = int(_params["AUX_TRANSPORTE_LIMITE_SMLMV"])


def set_integral_factor(factor: Decimal) -> None:
    """Compat: inyectar solo el factor integral."""
    set_params({"FACTOR_SALARIO_INTEGRAL": factor})


def calcular_ibc(ctx: ContextoEvaluacion) -> Decimal:
    base = ctx.AB
    if ctx.es_salario_integral:
        base = base * _params["FACTOR_SALARIO_INTEGRAL"]
    cap = ctx.SMLMV * _params["CAP_IBC_SMLMV"]
    piso = ctx.SMLMV * _params["PISO_IBC_SMLMV"]
    ibc = min(max(base, piso), cap)
    return round_ceiling_peso(ibc)


def parafiscal_aplica(ab: Decimal, smlmv: Decimal) -> bool:
    return ab < smlmv * _params["UMBRAL_PARAFISCAL_SMLMV"]


def aux_transporte_aplica(ab: Decimal, smlmv: Decimal) -> bool:
    return ab < smlmv * _params["AUX_TRANSPORTE_LIMITE_SMLMV"]
