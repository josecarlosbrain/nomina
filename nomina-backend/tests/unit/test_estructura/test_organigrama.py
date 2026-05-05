"""Tests — Organigrama."""
from __future__ import annotations
from uuid import uuid4
import pytest
from nomina.modules.estructura.organigrama.domain.entities import (
    Dependencia, NivelDependencia, construir_arbol,
)

def _dep(nombre, parent_id=None, **kw):
    return Dependencia(id=uuid4(), tenant_id=uuid4(), nombre=nombre, codigo=nombre[:3].upper(), nivel=NivelDependencia.GRUPO, parent_id=parent_id, **kw)

class TestConstruirArbol:
    def test_arbol_simple(self):
        raiz = _dep("Despacho")
        sec = _dep("Secretaría", parent_id=raiz.id)
        tree = construir_arbol([raiz, sec])
        assert len(tree) == 1
        assert tree[0].dependencia.nombre == "Despacho"
        assert len(tree[0].hijos) == 1
        assert tree[0].hijos[0].dependencia.nombre == "Secretaría"

    def test_arbol_vacio(self):
        assert construir_arbol([]) == []

    def test_multiples_raices(self):
        a = _dep("A")
        b = _dep("B")
        tree = construir_arbol([a, b])
        assert len(tree) == 2

    def test_arbol_profundo(self):
        raiz = _dep("L1")
        l2 = _dep("L2", parent_id=raiz.id)
        l3 = _dep("L3", parent_id=l2.id)
        tree = construir_arbol([raiz, l2, l3])
        assert len(tree) == 1
        assert len(tree[0].hijos) == 1
        assert len(tree[0].hijos[0].hijos) == 1
