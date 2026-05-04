"""M23 — Coordinador multi-agente determinístico."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Protocol
from uuid import UUID, uuid4

from ..domain.agentes import (
    EstadoTarea,
    Mensaje,
    Tarea,
    TipoMensaje,
)


class Agente(Protocol):
    nombre: str

    def handle(self, mensaje: Mensaje) -> Mensaje: ...


@dataclass
class AgenteBase:
    nombre: str
    handlers: dict[str, Callable[[dict], dict]]

    def handle(self, mensaje: Mensaje) -> Mensaje:
        fn = self.handlers.get(mensaje.comando)
        if fn is None:
            return Mensaje(
                id=uuid4(), origen=self.nombre, destino=mensaje.origen,
                tipo=TipoMensaje.ERROR, comando=mensaje.comando,
                payload={"error": f"comando desconocido {mensaje.comando}"},
                correlation_id=mensaje.id,
            )
        try:
            resultado = fn(mensaje.payload)
            return Mensaje(
                id=uuid4(), origen=self.nombre, destino=mensaje.origen,
                tipo=TipoMensaje.RESULTADO, comando=mensaje.comando,
                payload=resultado, correlation_id=mensaje.id,
            )
        except Exception as exc:
            return Mensaje(
                id=uuid4(), origen=self.nombre, destino=mensaje.origen,
                tipo=TipoMensaje.ERROR, comando=mensaje.comando,
                payload={"error": str(exc)}, correlation_id=mensaje.id,
            )


class Orquestador:
    def __init__(self) -> None:
        self._agentes: dict[str, Agente] = {}
        self._tareas: dict[UUID, Tarea] = {}
        self._log: list[Mensaje] = []

    def registrar(self, agente: Agente) -> None:
        self._agentes[agente.nombre] = agente

    def crear_tarea(
        self, descripcion: str, agente: str, comando: str, payload: dict,
        depende_de: list[UUID] | None = None,
    ) -> Tarea:
        t = Tarea(
            id=uuid4(), descripcion=descripcion, agente=agente,
            comando=comando, payload=payload,
            depende_de=depende_de or [],
        )
        self._tareas[t.id] = t
        return t

    def ejecutar_tarea(self, tarea_id: UUID) -> Tarea:
        t = self._tareas[tarea_id]
        # verificar dependencias
        for dep in t.depende_de:
            if self._tareas[dep].estado != EstadoTarea.COMPLETADA:
                t.estado = EstadoTarea.FALLIDA
                t.error = f"dependencia {dep} no completada"
                return t
        agente = self._agentes.get(t.agente)
        if agente is None:
            t.estado = EstadoTarea.FALLIDA
            t.error = f"agente {t.agente} no registrado"
            return t
        t.estado = EstadoTarea.EN_CURSO
        msg = Mensaje(
            id=uuid4(), origen="orquestador", destino=t.agente,
            tipo=TipoMensaje.COMANDO, comando=t.comando, payload=t.payload,
        )
        self._log.append(msg)
        resp = agente.handle(msg)
        self._log.append(resp)
        if resp.tipo == TipoMensaje.ERROR:
            t.estado = EstadoTarea.FALLIDA
            t.error = resp.payload.get("error", "error")
        else:
            t.estado = EstadoTarea.COMPLETADA
            t.resultado = resp.payload
        return t

    def ejecutar_flujo_cierre_nomina(self, periodo_id: UUID) -> dict:
        """Flujo canónico RF-23.1: liquidar → validar → dispersar → reportar."""
        t_liq = self.crear_tarea(
            "Liquidar nómina", "liquidador", "liquidar",
            {"periodo_id": str(periodo_id)},
        )
        t_val = self.crear_tarea(
            "Validar resultados", "validador", "validar",
            {"periodo_id": str(periodo_id)},
            depende_de=[t_liq.id],
        )
        t_pag = self.crear_tarea(
            "Dispersar pagos", "pagador", "dispersar",
            {"periodo_id": str(periodo_id)},
            depende_de=[t_val.id],
        )
        t_rep = self.crear_tarea(
            "Generar reportes", "reportero", "reportar",
            {"periodo_id": str(periodo_id)},
            depende_de=[t_pag.id],
        )
        tareas = [t_liq, t_val, t_pag, t_rep]
        for t in tareas:
            self.ejecutar_tarea(t.id)
            if t.estado == EstadoTarea.FALLIDA:
                break
        return {
            "tareas": [
                {"id": str(t.id), "desc": t.descripcion,
                 "estado": t.estado.value, "error": t.error}
                for t in tareas
            ],
            "exito": all(t.estado == EstadoTarea.COMPLETADA for t in tareas),
        }

    @property
    def log(self) -> list[Mensaje]:
        return list(self._log)
