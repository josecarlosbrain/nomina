"""M18 — Servicio Portal Operadoras."""
from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import UUID, uuid4

from ..domain.portal import (
    DIAS_VALIDEZ_API_KEY,
    ApiKey,
    ConsultaCupoRequest,
    ConsultaCupoResponse,
    OperadoraEstado,
    OperadoraLibranza,
    PortalError,
)


class PortalOperadorasService:
    def __init__(self) -> None:
        self._operadoras: dict[UUID, OperadoraLibranza] = {}
        self._keys: dict[str, ApiKey] = {}  # hash -> key

    def registrar_operadora(self, op: OperadoraLibranza) -> None:
        self._operadoras[op.id] = op

    def emitir_api_key(self, operadora_id: UUID, ahora: datetime) -> tuple[str, ApiKey]:
        op = self._operadoras.get(operadora_id)
        if op is None:
            raise PortalError("operadora no existe")
        if op.estado != OperadoraEstado.ACTIVA:
            raise PortalError("operadora no ACTIVA")
        token = secrets.token_urlsafe(32)
        h = hashlib.sha256(token.encode()).hexdigest()
        k = ApiKey(
            id=uuid4(), operadora_id=operadora_id, key_hash=h,
            fecha_emision=ahora,
            fecha_expiracion=ahora + timedelta(days=DIAS_VALIDEZ_API_KEY),
        )
        self._keys[h] = k
        return token, k

    def autenticar(self, token: str, ahora: datetime) -> ApiKey:
        h = hashlib.sha256(token.encode()).hexdigest()
        k = self._keys.get(h)
        if k is None or not k.vigente(ahora):
            raise PortalError("api key inválida o expirada")
        return k

    def revocar(self, token: str) -> None:
        h = hashlib.sha256(token.encode()).hexdigest()
        k = self._keys.get(h)
        if k is None:
            raise PortalError("key no existe")
        k.revocada = True

    def consultar_cupo(
        self,
        req: ConsultaCupoRequest,
        neto_empleado: Decimal,
        libranzas_actuales: Decimal,
    ) -> ConsultaCupoResponse:
        """RF-18.3: reutiliza regla M10 (50% neto)."""
        tope = neto_empleado * Decimal("0.5")
        disponible = tope - libranzas_actuales
        if disponible < 0:
            disponible = Decimal("0")
        ok = req.monto_mensual <= disponible
        return ConsultaCupoResponse(
            empleado_documento=req.empleado_documento,
            tiene_cupo=ok,
            cupo_disponible=disponible,
            neto_actual=neto_empleado,
            motivo="" if ok else f"monto {req.monto_mensual} excede disponible {disponible}",
        )
