"""Tests — Dotación domain entities."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.talento_humano.dotacion.domain.entities import (
    Articulo, EntregaDotacion, EstadoOrden, LineaOrdenCompra,
    OrdenCompra, TipoArticulo,
)
from nomina.modules.talento_humano.dotacion.application.dotacion_service import _entregas_esperadas


class TestOrdenCompra:
    def test_valor_total(self):
        oid = uuid4()
        lineas = [
            LineaOrdenCompra(id=uuid4(), orden_id=oid, articulo_id=uuid4(), talla="M", cantidad=10, valor_unitario=Decimal("50000")),
            LineaOrdenCompra(id=uuid4(), orden_id=oid, articulo_id=uuid4(), talla="L", cantidad=5, valor_unitario=Decimal("60000")),
        ]
        o = OrdenCompra(id=oid, tenant_id=uuid4(), proveedor_id=uuid4(), lineas=lineas)
        assert o.valor_total == Decimal("800000")  # 10*50000 + 5*60000

    def test_valor_total_sin_lineas(self):
        o = OrdenCompra(id=uuid4(), tenant_id=uuid4(), proveedor_id=uuid4())
        assert o.valor_total == Decimal("0")

    def test_subtotal_linea(self):
        l = LineaOrdenCompra(id=uuid4(), orden_id=uuid4(), articulo_id=uuid4(), talla="S", cantidad=3, valor_unitario=Decimal("25000"))
        assert l.subtotal == Decimal("75000")


class TestEntregasEsperadas:
    def test_enero(self):
        assert _entregas_esperadas(date(2026, 1, 15)) == 0

    def test_abril(self):
        assert _entregas_esperadas(date(2026, 4, 1)) == 1

    def test_agosto(self):
        assert _entregas_esperadas(date(2026, 8, 15)) == 2

    def test_diciembre(self):
        assert _entregas_esperadas(date(2026, 12, 1)) == 3


class TestArticulo:
    def test_crear(self):
        a = Articulo(
            id=uuid4(), tenant_id=uuid4(), nombre="Camisa manga larga",
            tipo=TipoArticulo.VESTIMENTA, tallas_disponibles=["S", "M", "L", "XL"],
        )
        assert a.activo is True
        assert len(a.tallas_disponibles) == 4
