"""M23 — Arquitectura Multi-Agente para orquestación de tareas de nómina.

Agentes especializados colaborativos:
- LiquidadorAgent: ejecuta motor de liquidación.
- ValidadorAgent: revisa cuadratura y reglas legales.
- PagadorAgent: prepara dispersión bancaria.
- ReporteroAgent: genera reportes post-cierre.
- CoordinadorAgent: orquesta el flujo entre los anteriores.

Implementación núcleo: protocolo determinístico basado en mensajes tipados,
sin dependencia de LLM. Cada agente tiene un handle(mensaje)->respuestas.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable
from uuid import UUID, uuid4


class TipoMensaje(str, Enum):
    COMANDO = "COMANDO"
    RESULTADO = "RESULTADO"
    ERROR = "ERROR"
    EVENTO = "EVENTO"


class EstadoTarea(str, Enum):
    PENDIENTE = "PENDIENTE"
    EN_CURSO = "EN_CURSO"
    COMPLETADA = "COMPLETADA"
    FALLIDA = "FALLIDA"


@dataclass
class Mensaje:
    id: UUID
    origen: str
    destino: str
    tipo: TipoMensaje
    comando: str
    payload: dict
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    correlation_id: UUID | None = None


@dataclass
class Tarea:
    id: UUID
    descripcion: str
    agente: str
    comando: str
    payload: dict
    estado: EstadoTarea = EstadoTarea.PENDIENTE
    resultado: Any = None
    error: str | None = None
    depende_de: list[UUID] = field(default_factory=list)
