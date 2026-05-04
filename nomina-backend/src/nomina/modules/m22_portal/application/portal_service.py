"""M22 — PortalService.

- Aislamiento: `_verificar_self(sesion, vinc)` y `_verificar_tenant(sesion, t)`.
- LEGAL-07 POST_RETIREMENT_ACCESS:
    * Ex-empleados conservan acceso de SOLO LECTURA por 10 años tras el retiro.
    * Toda consulta post-retiro genera entrada en `audit_log` con motivo
      `POST_RETIREMENT_ACCESS`.
    * Escritura (radicar solicitudes) está bloqueada para post-retiro.
- Rate limiting: stub para hook futuro.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Any, Optional
from uuid import UUID

from ..domain.exceptions import (
    AccesoExpiradoError,
    AccesoNoAutorizadoError,
    TenantMismatchError,
)
from ..domain.sesion_empleado import EstadoVinculacionPortal, SesionEmpleado

VENTANA_POST_RETIRO_DIAS = 365 * 10  # LEGAL-07: 10 años (CST art. 488)


@dataclass
class AuditLogStub:
    registros: list[dict] = field(default_factory=list)

    def registrar(
        self,
        *,
        motivo: str,
        vinculacion_id: UUID,
        tenant_id: UUID,
        recurso: str,
        detalle: Optional[dict] = None,
    ) -> None:
        self.registros.append(
            {
                "motivo": motivo,
                "vinculacion_id": vinculacion_id,
                "tenant_id": tenant_id,
                "recurso": recurso,
                "detalle": detalle or {},
            }
        )

    def entradas_por_motivo(self, motivo: str) -> list[dict]:
        return [r for r in self.registros if r["motivo"] == motivo]


class PortalService:
    def __init__(self, audit_log: Optional[AuditLogStub] = None) -> None:
        self._audit = audit_log or AuditLogStub()

    # ----- Guardas -----
    def _verificar_self(
        self, sesion: SesionEmpleado, vinculacion_id: UUID
    ) -> None:
        if vinculacion_id != sesion.vinculacion_id:
            raise AccesoNoAutorizadoError(
                f"vinculacion {vinculacion_id} no corresponde a la sesion"
            )

    def _verificar_tenant(
        self, sesion: SesionEmpleado, tenant_recurso: Optional[UUID]
    ) -> None:
        if tenant_recurso is not None and tenant_recurso != sesion.tenant_id:
            raise TenantMismatchError(
                f"recurso en tenant {tenant_recurso}; sesion en {sesion.tenant_id}"
            )

    def _verificar_lectura(
        self, sesion: SesionEmpleado, recurso: str
    ) -> bool:
        """Devuelve True si es acceso post-retiro (para auditar). Lanza si expiró."""
        if sesion.estado == EstadoVinculacionPortal.ACTIVA:
            return False
        if sesion.estado == EstadoVinculacionPortal.SUSPENDIDA:
            raise AccesoNoAutorizadoError("vinculación suspendida")
        # TERMINADA → chequear ventana LEGAL-07
        if sesion.fecha_retiro is None:
            raise AccesoNoAutorizadoError("terminada sin fecha_retiro")
        dias = (date.today() - sesion.fecha_retiro).days
        if dias > VENTANA_POST_RETIRO_DIAS:
            raise AccesoExpiradoError(
                f"LEGAL-07: ventana 10 años expirada ({dias} días desde retiro)"
            )
        return True

    def _verificar_escritura(self, sesion: SesionEmpleado) -> None:
        if sesion.estado != EstadoVinculacionPortal.ACTIVA:
            raise AccesoNoAutorizadoError(
                "escritura no permitida fuera de estado ACTIVA"
            )

    def _auditar_post_retiro(
        self, sesion: SesionEmpleado, recurso: str, detalle: Optional[dict] = None
    ) -> None:
        self._audit.registrar(
            motivo="POST_RETIREMENT_ACCESS",
            vinculacion_id=sesion.vinculacion_id,
            tenant_id=sesion.tenant_id,
            recurso=recurso,
            detalle=detalle,
        )

    # ----- Casos de uso -----
    def consultar_desprendible(
        self,
        sesion: SesionEmpleado,
        vinculacion_id: UUID,
        periodo_id: UUID,
        tenant_recurso: Optional[UUID] = None,
    ) -> dict:
        self._verificar_self(sesion, vinculacion_id)
        self._verificar_tenant(sesion, tenant_recurso)
        post = self._verificar_lectura(sesion, "desprendible")
        if post:
            self._auditar_post_retiro(sesion, "desprendible", {"periodo_id": str(periodo_id)})
        # MVP: devolvemos descriptor; integración real con M17 en siguiente iteración
        return {
            "recurso": "desprendible",
            "vinculacion_id": vinculacion_id,
            "periodo_id": periodo_id,
        }

    def consultar_saldo_vacaciones(
        self,
        sesion: SesionEmpleado,
        vinculacion_id: UUID,
        tenant_recurso: Optional[UUID] = None,
    ) -> dict:
        self._verificar_self(sesion, vinculacion_id)
        self._verificar_tenant(sesion, tenant_recurso)
        post = self._verificar_lectura(sesion, "saldo_vacaciones")
        if post:
            self._auditar_post_retiro(sesion, "saldo_vacaciones")
        return {"recurso": "saldo_vacaciones", "vinculacion_id": vinculacion_id}

    def radicar_solicitud_vacaciones(
        self,
        sesion: SesionEmpleado,
        vinculacion_id: UUID,
        fecha_inicio: date,
        fecha_fin: date,
        tenant_recurso: Optional[UUID] = None,
    ) -> dict:
        self._verificar_self(sesion, vinculacion_id)
        self._verificar_tenant(sesion, tenant_recurso)
        self._verificar_escritura(sesion)
        return {
            "recurso": "solicitud_vacaciones",
            "vinculacion_id": vinculacion_id,
            "fecha_inicio": fecha_inicio,
            "fecha_fin": fecha_fin,
        }

    def descargar_certificado_ingresos(
        self,
        sesion: SesionEmpleado,
        vinculacion_id: UUID,
        anio: int,
        tenant_recurso: Optional[UUID] = None,
    ) -> dict:
        self._verificar_self(sesion, vinculacion_id)
        self._verificar_tenant(sesion, tenant_recurso)
        post = self._verificar_lectura(sesion, "certificado_ingresos")
        if post:
            self._auditar_post_retiro(sesion, "certificado_ingresos", {"anio": anio})
        return {
            "recurso": "certificado_ingresos",
            "vinculacion_id": vinculacion_id,
            "anio": anio,
        }
