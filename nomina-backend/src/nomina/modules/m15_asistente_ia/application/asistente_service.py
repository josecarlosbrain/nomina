"""M15 — Servicio Asistente IA (núcleo determinístico, LLM-agnóstico)."""
from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Callable
from uuid import UUID, uuid4

from ..domain.asistente import (
    ConsultaUsuario,
    Intencion,
    RespuestaAsistente,
    Rol,
    clasificar_intencion,
)


Handler = Callable[[ConsultaUsuario], tuple[str, dict]]

# Roles autorizados por intención (principio de mínimo privilegio)
ACL: dict[Intencion, set[Rol]] = {
    Intencion.SALDO_VACACIONES: {Rol.EMPLEADO, Rol.LIQUIDADOR, Rol.JEFE_TALENTO},
    Intencion.ULTIMO_PAGO: {Rol.EMPLEADO, Rol.LIQUIDADOR, Rol.TESORERO},
    Intencion.CONSULTAR_EMBARGOS: {Rol.EMPLEADO, Rol.LIQUIDADOR, Rol.AUDITOR},
    Intencion.CONSULTAR_LIBRANZAS: {Rol.EMPLEADO, Rol.LIQUIDADOR, Rol.AUDITOR},
    Intencion.CONSULTAR_HISTORICO: {Rol.EMPLEADO, Rol.LIQUIDADOR, Rol.AUDITOR},
    Intencion.INCAPACIDADES_PENDIENTES: {Rol.EMPLEADO, Rol.LIQUIDADOR},
    Intencion.CERTIFICADO_INGRESOS: {Rol.EMPLEADO, Rol.LIQUIDADOR},
}

# Intenciones que exponen datos sensibles (valores monetarios/identificadores)
INTENCIONES_SENSIBLES = {
    Intencion.ULTIMO_PAGO,
    Intencion.CONSULTAR_HISTORICO,
    Intencion.CONSULTAR_LIBRANZAS,
    Intencion.CONSULTAR_EMBARGOS,
    Intencion.CERTIFICADO_INGRESOS,
}


class AccesoDenegadoError(PermissionError):
    pass


class AsistenteService:
    def __init__(self) -> None:
        self._handlers: dict[Intencion, Handler] = {}
        self._auditoria: list[dict] = []

    def registrar_handler(self, intencion: Intencion, handler: Handler) -> None:
        self._handlers[intencion] = handler

    def responder(self, consulta: ConsultaUsuario) -> RespuestaAsistente:
        intencion = clasificar_intencion(consulta.texto)
        permitidos = ACL.get(intencion, set())
        if intencion != Intencion.DESCONOCIDA and consulta.rol not in permitidos:
            self._auditar(consulta, intencion, "DENEGADO")
            raise AccesoDenegadoError(
                f"rol {consulta.rol.value} no puede {intencion.value}"
            )
        if intencion == Intencion.DESCONOCIDA:
            self._auditar(consulta, intencion, "DESCONOCIDA")
            return RespuestaAsistente(
                consulta_id=consulta.id, intencion=intencion,
                texto="No comprendí tu solicitud. Intenta reformularla.",
                datos={}, sensible=False,
            )
        handler = self._handlers.get(intencion)
        if handler is None:
            self._auditar(consulta, intencion, "SIN_HANDLER")
            return RespuestaAsistente(
                consulta_id=consulta.id, intencion=intencion,
                texto="Funcionalidad no disponible en este momento.",
                datos={}, sensible=False,
            )
        texto, datos = handler(consulta)
        self._auditar(consulta, intencion, "OK")
        return RespuestaAsistente(
            consulta_id=consulta.id, intencion=intencion,
            texto=texto, datos=datos,
            sensible=intencion in INTENCIONES_SENSIBLES,
        )

    def _auditar(self, consulta: ConsultaUsuario, intencion: Intencion, resultado: str) -> None:
        self._auditoria.append({
            "consulta_id": str(consulta.id),
            "usuario_id": str(consulta.usuario_id),
            "rol": consulta.rol.value,
            "intencion": intencion.value,
            "resultado": resultado,
            "texto_hash": str(hash(consulta.texto)),
            "timestamp": consulta.timestamp.isoformat(),
        })

    def auditoria(self) -> list[dict]:
        return list(self._auditoria)

    def redactar_sensibles(self, texto: str) -> str:
        # cédulas (7-10 dígitos) y salarios ($ xxxxxxx)
        texto = re.sub(r"\b\d{7,10}\b", "***", texto)
        texto = re.sub(r"\$\s*[\d\.,]+", "$***", texto)
        return texto
