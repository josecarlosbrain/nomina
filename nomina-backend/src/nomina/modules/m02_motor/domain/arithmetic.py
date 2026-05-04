"""M02 — Aritmética Decimal y redondeo (BR-M02-02, RNF-01)."""
from __future__ import annotations

from decimal import ROUND_CEILING, ROUND_HALF_EVEN, Decimal, getcontext

getcontext().prec = 28

PESO = Decimal("1")
SAFE_DIV_PRECISION = Decimal("0.000001")


def to_decimal(v) -> Decimal:
    """Convierte a Decimal. Rechaza floats explícitamente (no precisión binaria)."""
    if isinstance(v, float):
        raise TypeError("to_decimal: float no permitido (usar Decimal o str)")
    if isinstance(v, Decimal):
        return v
    if isinstance(v, (int, str)):
        return Decimal(v)
    raise TypeError(f"to_decimal: tipo no soportado: {type(v).__name__}")


def round_ceiling_peso(v: Decimal) -> Decimal:
    """Redondeo al peso (entero) hacia arriba (RNF-01)."""
    return Decimal(v).quantize(PESO, rounding=ROUND_CEILING)


def safe_divide(a: Decimal, b: Decimal) -> Decimal:
    if b == 0:
        raise ZeroDivisionError("División por cero en fórmula")
    return (Decimal(a) / Decimal(b)).quantize(SAFE_DIV_PRECISION, rounding=ROUND_HALF_EVEN)
