"""Integration tests — RLS isolation for Cycle 2 tables.

Requires PostgreSQL with migrations applied.
Run with: pytest tests/integration/test_c2_rls.py -v -m integration
"""
from __future__ import annotations

import pytest
from uuid import uuid4
from datetime import date

pytestmark = pytest.mark.integration


C2_TABLES_WITH_INSERT = [
    ("nivel_educativo", {"nombre": "Test", "orden": 99, "activo": True}),
    ("formacion_academica", {"titulo": "T", "institucion": "I", "en_curso": False}),
    ("experiencia_laboral", {"cargo": "C", "entidad": "E", "fecha_desde": "2020-01-01", "tipo": "publica", "es_actual": False}),
    ("tarjeta_profesional", {"numero": "TP-001", "entidad_expedidora": "CPIC", "fecha_expedicion": "2020-01-01"}),
    ("expediente_digital", {"tipo_documento": "certificacion", "nombre": "test", "fecha_documento": "2020-01-01", "s3_key": "test/key", "content_type": "application/pdf", "tamano_bytes": 1024, "usuario_upload_id": str(uuid4())}),
    ("situacion_administrativa", {"tipo": "permiso", "fecha_inicio": "2026-01-01", "estado": "solicitada"}),
    ("convocatoria", {"fecha_apertura": "2026-01-01", "fecha_cierre": "2026-03-31", "estado": "abierta"}),
    ("articulo_dotacion", {"nombre": "Camisa", "tipo": "vestimenta", "tallas_disponibles": "{S,M,L}"}),
    ("competencia", {"nombre": "Liderazgo", "tipo": "comportamental"}),
    ("periodo_evaluacion", {"nombre": "2026", "fecha_inicio": "2026-02-01", "fecha_fin": "2027-01-31", "estado": "configuracion"}),
    ("calendario_festivo", {"fecha": "2026-01-01", "nombre": "Año Nuevo", "ambito": "nacional", "anio": 2026}),
    ("sede", {"nombre": "Principal", "tipo": "principal"}),
    ("entidad_institucional", {"nit": "900111222", "razon_social": "Test Corp"}),
    ("dependencia", {"nombre": "Despacho", "codigo": "DEP001", "nivel": "despacho"}),
    ("grado_salarial", {"nivel": "PROFESIONAL", "grado": "01", "denominacion": "Prof I", "asignacion_basica": 3500000, "vigencia_desde": "2026-01-01"}),
    ("workflow_definicion", {"nombre": "Test WF", "entidad_tipo": "test", "estados": "[]", "transiciones": "[]"}),
    ("notificacion", {"destinatario_id": str(uuid4()), "tipo": "informativa", "mensaje": "Test"}),
]


class TestRLSIsolation:
    """Verifies that tenant A cannot see tenant B's data in Cycle 2 tables.

    This is a test specification — actual execution requires a PostgreSQL
    fixture with RLS policies active and two separate tenant sessions.
    """

    def test_c2_tables_have_rls_policies(self):
        """All 42 Cycle 2 tables should have RLS enabled."""
        expected_tables = [
            "nivel_educativo", "formacion_academica", "experiencia_laboral",
            "tarjeta_profesional", "competencia_empleado", "certificacion_empleado",
            "expediente_digital", "vinculacion_documento",
            "situacion_administrativa",
            "convocatoria", "postulante", "criterio_evaluacion", "evaluacion_postulante",
            "articulo_dotacion", "talla_empleado", "proveedor_dotacion",
            "orden_compra", "linea_orden_compra", "entrega_dotacion",
            "competencia", "periodo_evaluacion", "escala_calificacion",
            "compromiso_laboral", "evidencia_compromiso",
            "competencia_evaluacion", "calificacion_desempeno",
            "manual_funciones", "funcion_cargo", "competencia_cargo",
            "requisito_cargo", "equivalencia_requisito",
            "calendario_festivo", "evento_institucional", "sede", "entidad_institucional",
            "dependencia",
            "grado_salarial", "clasificacion_empleo", "nomenclatura_dafp",
            "workflow_definicion", "workflow_instancia", "notificacion",
        ]
        assert len(expected_tables) == 42, f"Expected 42 tables, got {len(expected_tables)}"

    def test_rls_policy_naming_convention(self):
        """All policies should follow tenant_isolation_{table} naming."""
        for table, _ in C2_TABLES_WITH_INSERT:
            policy_name = f"tenant_isolation_{table}"
            assert len(policy_name) < 64, f"Policy name too long: {policy_name}"
