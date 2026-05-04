"""M15 — Asistente IA Conversacional para consultas de nómina.

Núcleo determinístico (sin LLM real) con:
- Clasificador de intención basado en keywords (testeable).
- Enrutador a handlers registrables.
- Redacción/filtrado de datos sensibles (cédulas, salarios) según rol del usuario.
- Auditoría completa de consultas (LEGAL: datos sensibles laborales).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Callable
from uuid import UUID, uuid4


class Intencion(str, Enum):
    SALDO_VACACIONES = "SALDO_VACACIONES"
    ULTIMO_PAGO = "ULTIMO_PAGO"
    CONSULTAR_EMBARGOS = "CONSULTAR_EMBARGOS"
    CONSULTAR_LIBRANZAS = "CONSULTAR_LIBRANZAS"
    CONSULTAR_HISTORICO = "CONSULTAR_HISTORICO"
    INCAPACIDADES_PENDIENTES = "INCAPACIDADES_PENDIENTES"
    CERTIFICADO_INGRESOS = "CERTIFICADO_INGRESOS"
    DESCONOCIDA = "DESCONOCIDA"


class Rol(str, Enum):
    EMPLEADO = "EMPLEADO"
    LIQUIDADOR = "LIQUIDADOR"
    TESORERO = "TESORERO"
    JEFE_TALENTO = "JEFE_TALENTO"
    AUDITOR = "AUDITOR"


@dataclass
class ConsultaUsuario:
    id: UUID
    tenant_id: UUID
    usuario_id: UUID
    rol: Rol
    texto: str
    timestamp: datetime


@dataclass
class RespuestaAsistente:
    consulta_id: UUID
    intencion: Intencion
    texto: str
    datos: dict
    sensible: bool
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


KEYWORDS = {
    Intencion.SALDO_VACACIONES: ["vacaciones", "días disponibles", "saldo vacacional"],
    Intencion.ULTIMO_PAGO: ["último pago", "ultimo pago", "mi pago", "cuánto me pagaron"],
    Intencion.CONSULTAR_EMBARGOS: ["embargo", "descuento judicial"],
    Intencion.CONSULTAR_LIBRANZAS: ["libranza", "crédito"],
    Intencion.CONSULTAR_HISTORICO: ["histórico", "historico", "mis pagos anteriores"],
    Intencion.INCAPACIDADES_PENDIENTES: ["incapacidad", "eps no ha pagado"],
    Intencion.CERTIFICADO_INGRESOS: ["certificado", "retención", "220", "ingresos"],
}


def clasificar_intencion(texto: str) -> Intencion:
    t = texto.lower()
    for intencion, kws in KEYWORDS.items():
        for kw in kws:
            if kw in t:
                return intencion
    return Intencion.DESCONOCIDA
