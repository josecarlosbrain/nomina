"""Tests — Workflow + Exportadores."""
from __future__ import annotations
from uuid import uuid4
import pytest
from nomina.modules.integraciones.workflow.domain.entities import (
    WorkflowDefinicion, WorkflowEstado, WorkflowTransicion,
)
from nomina.modules.integraciones.exportadores.sigep import exportar_sigep_csv, validar_datos_sigep
from nomina.modules.integraciones.exportadores.dafp import exportar_dafp_csv

class TestWorkflowValidacion:
    def test_valido(self):
        wf = WorkflowDefinicion(
            id=uuid4(), tenant_id=uuid4(), nombre="Test", entidad_tipo="test",
            estados=[
                WorkflowEstado(nombre="inicio", es_inicial=True),
                WorkflowEstado(nombre="fin", es_final=True),
            ],
            transiciones=[WorkflowTransicion(desde="inicio", hacia="fin")],
        )
        assert wf.validar() == []

    def test_sin_estado_inicial(self):
        wf = WorkflowDefinicion(
            id=uuid4(), tenant_id=uuid4(), nombre="Test", entidad_tipo="test",
            estados=[WorkflowEstado(nombre="fin", es_final=True)],
            transiciones=[],
        )
        errores = wf.validar()
        assert any("inicial" in e for e in errores)

    def test_sin_estado_final(self):
        wf = WorkflowDefinicion(
            id=uuid4(), tenant_id=uuid4(), nombre="Test", entidad_tipo="test",
            estados=[WorkflowEstado(nombre="inicio", es_inicial=True)],
            transiciones=[],
        )
        errores = wf.validar()
        assert any("final" in e for e in errores)

    def test_transicion_estado_inexistente(self):
        wf = WorkflowDefinicion(
            id=uuid4(), tenant_id=uuid4(), nombre="Test", entidad_tipo="test",
            estados=[
                WorkflowEstado(nombre="inicio", es_inicial=True),
                WorkflowEstado(nombre="fin", es_final=True),
            ],
            transiciones=[WorkflowTransicion(desde="inicio", hacia="fantasma")],
        )
        errores = wf.validar()
        assert any("inexistente" in e for e in errores)

class TestSigepExport:
    def test_exportar_csv(self):
        data = [{"tipo_documento": "CC", "numero_documento": "123", "primer_apellido": "Test", "primer_nombre": "User"}]
        csv_bytes = exportar_sigep_csv(data)
        assert b"tipo_documento" in csv_bytes
        assert b"123" in csv_bytes

    def test_validar_campo_vacio(self):
        data = [{"id": uuid4(), "tipo_documento": "CC", "numero_documento": "", "primer_apellido": "Test", "primer_nombre": "User"}]
        errores = validar_datos_sigep(data)
        assert len(errores) == 1
        assert errores[0].campo == "numero_documento"

class TestDafpExport:
    def test_exportar_csv(self):
        data = [{"codigo_dependencia": "001", "nombre_dependencia": "Test", "denominacion_cargo": "Dir"}]
        csv_bytes = exportar_dafp_csv(data)
        assert b"codigo_dependencia" in csv_bytes
