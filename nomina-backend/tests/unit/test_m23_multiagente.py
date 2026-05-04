"""Tests M23 — Arquitectura Multi-Agente."""
from __future__ import annotations

from uuid import uuid4

import pytest

from nomina.modules.m23_multiagente.application.orquestador import (
    AgenteBase,
    Orquestador,
)
from nomina.modules.m23_multiagente.domain.agentes import (
    EstadoTarea,
    Mensaje,
    TipoMensaje,
)


def _agente(nombre, handlers):
    return AgenteBase(nombre=nombre, handlers=handlers)


def test_agente_handle_comando_ok():
    a = _agente("liquidador", {
        "liquidar": lambda p: {"netos": 5000000, "empleados": 10}
    })
    m = Mensaje(id=uuid4(), origen="o", destino="liquidador",
                tipo=TipoMensaje.COMANDO, comando="liquidar", payload={})
    r = a.handle(m)
    assert r.tipo == TipoMensaje.RESULTADO
    assert r.payload["netos"] == 5000000


def test_agente_comando_desconocido():
    a = _agente("x", {})
    m = Mensaje(id=uuid4(), origen="o", destino="x",
                tipo=TipoMensaje.COMANDO, comando="raro", payload={})
    r = a.handle(m)
    assert r.tipo == TipoMensaje.ERROR


def test_agente_maneja_excepcion():
    def boom(p):
        raise RuntimeError("fail")
    a = _agente("x", {"c": boom})
    m = Mensaje(id=uuid4(), origen="o", destino="x",
                tipo=TipoMensaje.COMANDO, comando="c", payload={})
    r = a.handle(m)
    assert r.tipo == TipoMensaje.ERROR
    assert "fail" in r.payload["error"]


def test_orquestador_ejecuta_tarea_simple():
    orq = Orquestador()
    orq.registrar(_agente("liquidador", {"liquidar": lambda p: {"ok": True}}))
    t = orq.crear_tarea("x", "liquidador", "liquidar", {})
    orq.ejecutar_tarea(t.id)
    assert t.estado == EstadoTarea.COMPLETADA
    assert t.resultado == {"ok": True}


def test_orquestador_agente_no_registrado():
    orq = Orquestador()
    t = orq.crear_tarea("x", "noexiste", "c", {})
    orq.ejecutar_tarea(t.id)
    assert t.estado == EstadoTarea.FALLIDA


def test_orquestador_respeta_dependencias():
    orq = Orquestador()
    orq.registrar(_agente("a", {"c1": lambda p: {"ok": 1}}))
    orq.registrar(_agente("b", {"c2": lambda p: {"ok": 2}}))
    t1 = orq.crear_tarea("t1", "a", "c1", {})
    t2 = orq.crear_tarea("t2", "b", "c2", {}, depende_de=[t1.id])
    # ejecuto t2 primero — debe fallar
    orq.ejecutar_tarea(t2.id)
    assert t2.estado == EstadoTarea.FALLIDA


def test_flujo_cierre_nomina_feliz():
    orq = Orquestador()
    orq.registrar(_agente("liquidador", {"liquidar": lambda p: {"netos": 1}}))
    orq.registrar(_agente("validador", {"validar": lambda p: {"ok": True}}))
    orq.registrar(_agente("pagador", {"dispersar": lambda p: {"archivo": "X"}}))
    orq.registrar(_agente("reportero", {"reportar": lambda p: {"pdf": "Y"}}))
    res = orq.ejecutar_flujo_cierre_nomina(uuid4())
    assert res["exito"] is True
    assert len(res["tareas"]) == 4
    assert all(t["estado"] == "COMPLETADA" for t in res["tareas"])


def test_flujo_cierre_falla_en_validacion_detiene():
    orq = Orquestador()
    orq.registrar(_agente("liquidador", {"liquidar": lambda p: {"netos": 1}}))
    def boom(p): raise RuntimeError("cuadratura falla")
    orq.registrar(_agente("validador", {"validar": boom}))
    orq.registrar(_agente("pagador", {"dispersar": lambda p: {}}))
    orq.registrar(_agente("reportero", {"reportar": lambda p: {}}))
    res = orq.ejecutar_flujo_cierre_nomina(uuid4())
    assert res["exito"] is False
    estados = [t["estado"] for t in res["tareas"]]
    assert "COMPLETADA" in estados  # liquidador
    assert "FALLIDA" in estados     # validador


def test_log_registra_mensajes():
    orq = Orquestador()
    orq.registrar(_agente("a", {"c": lambda p: {"ok": 1}}))
    t = orq.crear_tarea("x", "a", "c", {})
    orq.ejecutar_tarea(t.id)
    assert len(orq.log) == 2  # comando + resultado
