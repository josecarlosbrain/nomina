"""M02 — DSL parser/evaluator (rojo)."""
from __future__ import annotations

from decimal import Decimal

import pytest

from nomina.modules.m02_motor.domain.dsl import (
    FormulaEvalError,
    FormulaParseError,
    evaluate,
    extract_identifiers,
    parse,
)


def _vars(**kw):
    return {k: Decimal(str(v)) for k, v in kw.items()}


# ---- parser ----

def test_parse_numero_simple():
    assert evaluate("1000", _vars()) == Decimal("1000")


def test_parse_aritmetica_basica():
    assert evaluate("2 + 3 * 4", _vars()) == Decimal("14")


def test_parse_parentesis():
    assert evaluate("(2 + 3) * 4", _vars()) == Decimal("20")


def test_parse_unario_negativo():
    assert evaluate("-5 + 10", _vars()) == Decimal("5")


def test_variable_resolucion():
    assert evaluate("AB * 0.04", _vars(AB=1000000)) == Decimal("40000.00")


def test_division_decimal_exacta():
    # 1/3 con prec 28 → no float
    r = evaluate("1 / 3", _vars())
    assert isinstance(r, Decimal)
    assert str(r).startswith("0.333333333")


def test_funcion_min_max():
    assert evaluate("min(10, 5)", _vars()) == Decimal("5")
    assert evaluate("max(10, 5)", _vars()) == Decimal("10")


def test_funcion_if_true_branch():
    assert evaluate("if(1, 100, 200)", _vars()) == Decimal("100")


def test_funcion_if_false_branch():
    assert evaluate("if(0, 100, 200)", _vars()) == Decimal("200")


def test_funcion_floor_ceiling():
    assert evaluate("floor(10.7)", _vars()) == Decimal("10")
    assert evaluate("ceiling(10.1)", _vars()) == Decimal("11")


def test_whitelist_funcion_desconocida_rechaza():
    with pytest.raises(FormulaEvalError, match="whitelist|función"):
        evaluate("sqrt(16)", _vars())


def test_variable_desconocida_rechaza():
    with pytest.raises(FormulaEvalError, match="variable|desconocid"):
        evaluate("FOO + 1", _vars())


def test_division_por_cero_rechaza():
    with pytest.raises(ZeroDivisionError):
        evaluate("10 / 0", _vars())


def test_sintaxis_invalida():
    with pytest.raises(FormulaParseError):
        parse("2 + + +")


def test_extract_identifiers():
    ids = extract_identifiers("AB * 0.04 + SMLMV - if(dias_laborados, 1, 0)")
    assert "AB" in ids and "SMLMV" in ids and "dias_laborados" in ids
    # funciones no son identificadores de variables
    assert "if" not in ids


def test_to_decimal_rechaza_float():
    from nomina.modules.m02_motor.domain.arithmetic import to_decimal
    with pytest.raises(TypeError):
        to_decimal(1.5)


def test_round_ceiling_peso():
    from nomina.modules.m02_motor.domain.arithmetic import round_ceiling_peso
    assert round_ceiling_peso(Decimal("100.01")) == Decimal("101")
    assert round_ceiling_peso(Decimal("100.00")) == Decimal("100")
    assert round_ceiling_peso(Decimal("100.99")) == Decimal("101")
