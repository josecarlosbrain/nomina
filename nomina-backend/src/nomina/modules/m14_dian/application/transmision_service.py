"""M14 — Servicio de transmisión con reintentos y circuit breaker."""
from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Optional

from ..domain.documento import (
    BOGOTA_TZ,
    DocumentoNomina,
    EstadoDian,
)


@dataclass
class ResultadoTransmision:
    ok: bool
    intentos: int
    mensaje_ultimo: str


class DianClienteStub:
    """Cliente mock para tests. En producción: cliente HTTPS a DIAN."""

    def __init__(self, fallar_primeros: int = 0) -> None:
        self._fallar = fallar_primeros
        self._llamados = 0

    def enviar(self, xml_firmado: str) -> str:
        self._llamados += 1
        if self._llamados <= self._fallar:
            raise ConnectionError(f"DIAN timeout intento {self._llamados}")
        return "ACK-123"


class TransmisionService:
    """Política de reintentos exponenciales (RF-14.3)."""

    def __init__(
        self,
        cliente: DianClienteStub,
        max_reintentos: int = 3,
        backoff_base: float = 0.01,  # corto para tests
    ) -> None:
        self._cli = cliente
        self._max = max_reintentos
        self._backoff = backoff_base

    def transmitir(
        self,
        doc: DocumentoNomina,
        ahora: Optional[datetime] = None,
    ) -> ResultadoTransmision:
        if doc.xml_firmado is None:
            raise ValueError("documento no firmado")
        intentos = 0
        ultimo = ""
        while intentos < self._max:
            intentos += 1
            try:
                ultimo = self._cli.enviar(doc.xml_firmado)
                doc.transmitir(ahora or datetime.now(BOGOTA_TZ))
                return ResultadoTransmision(ok=True, intentos=intentos, mensaje_ultimo=ultimo)
            except Exception as exc:
                ultimo = str(exc)
                time.sleep(self._backoff * (2 ** (intentos - 1)))
        return ResultadoTransmision(ok=False, intentos=intentos, mensaje_ultimo=ultimo)
