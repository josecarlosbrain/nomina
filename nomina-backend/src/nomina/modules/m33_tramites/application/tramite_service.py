"""M33 --- Servicio de Tramites (EPS/Incapacidad tracking)."""
from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal
from uuid import UUID, uuid4

from ..domain.tramite import EstadoTramite, Tramite, TramiteError, TipoTramite


class TramiteService:

    def __init__(self) -> None:
        self._store: dict[UUID, Tramite] = {}

    # ------------------------------------------------------------------
    # Commands
    # ------------------------------------------------------------------

    def radicar(
        self,
        tenant_id: UUID,
        vinculacion_id: UUID,
        tipo: TipoTramite,
        entidad: str,
        radicado: str,
        fecha_radicacion: date,
        valor_reclamado: Decimal,
        fecha_vencimiento: date | None = None,
        observaciones: str = "",
        incapacidad_id: UUID | None = None,
    ) -> Tramite:
        tramite = Tramite(
            id=uuid4(),
            tenant_id=tenant_id,
            vinculacion_id=vinculacion_id,
            tipo=tipo,
            entidad=entidad,
            radicado=radicado,
            fecha_radicacion=fecha_radicacion,
            valor_reclamado=valor_reclamado,
            valor_reconocido=None,
            estado=EstadoTramite.RADICADO,
            fecha_vencimiento=fecha_vencimiento,
            observaciones=observaciones,
            incapacidad_id=incapacidad_id,
            creado_at=datetime.utcnow(),
        )
        self._store[tramite.id] = tramite
        return tramite

    def actualizar_estado(
        self,
        tramite_id: UUID,
        estado: EstadoTramite,
        valor_reconocido: Decimal | None = None,
        observaciones: str | None = None,
    ) -> Tramite:
        tramite = self._store.get(tramite_id)
        if tramite is None:
            raise TramiteError("Tramite no encontrado")
        tramite.estado = estado
        if valor_reconocido is not None:
            tramite.valor_reconocido = valor_reconocido
        if observaciones is not None:
            tramite.observaciones = observaciones
        tramite.actualizado_at = datetime.utcnow()
        return tramite

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def listar(
        self,
        tenant_id: UUID,
        vinculacion_id: UUID | None = None,
        tipo: TipoTramite | None = None,
        estado: EstadoTramite | None = None,
    ) -> list[Tramite]:
        resultado: list[Tramite] = []
        for t in self._store.values():
            if t.tenant_id != tenant_id:
                continue
            if vinculacion_id is not None and t.vinculacion_id != vinculacion_id:
                continue
            if tipo is not None and t.tipo != tipo:
                continue
            if estado is not None and t.estado != estado:
                continue
            resultado.append(t)
        return resultado

    def proximos_vencer(self, tenant_id: UUID, dias: int = 30) -> list[Tramite]:
        """Return tramites expiring within the next *dias* days."""
        hoy = date.today()
        limite = hoy + timedelta(days=dias)
        resultado: list[Tramite] = []
        for t in self._store.values():
            if t.tenant_id != tenant_id:
                continue
            if t.fecha_vencimiento is None:
                continue
            if t.estado in (EstadoTramite.PAGADO, EstadoTramite.RECHAZADO, EstadoTramite.VENCIDO):
                continue
            if hoy <= t.fecha_vencimiento <= limite:
                resultado.append(t)
        resultado.sort(key=lambda x: x.fecha_vencimiento)  # type: ignore[arg-type]
        return resultado

    def resumen_por_entidad(self, tenant_id: UUID) -> dict:
        """Totals by entity: reclamado, reconocido, pendiente."""
        entidades: dict[str, dict[str, Decimal]] = defaultdict(
            lambda: {
                "total_reclamado": Decimal("0"),
                "total_reconocido": Decimal("0"),
                "total_pendiente": Decimal("0"),
                "cantidad": Decimal("0"),
            }
        )
        for t in self._store.values():
            if t.tenant_id != tenant_id:
                continue
            e = entidades[t.entidad]
            e["total_reclamado"] += t.valor_reclamado
            e["cantidad"] += Decimal("1")
            if t.valor_reconocido is not None:
                e["total_reconocido"] += t.valor_reconocido
            if t.estado not in (EstadoTramite.PAGADO, EstadoTramite.RECHAZADO):
                e["total_pendiente"] += t.valor_reclamado

        return {
            entidad: {
                "total_reclamado": str(vals["total_reclamado"]),
                "total_reconocido": str(vals["total_reconocido"]),
                "total_pendiente": str(vals["total_pendiente"]),
                "cantidad": int(vals["cantidad"]),
            }
            for entidad, vals in entidades.items()
        }

    def conciliacion_incapacidades(self, tenant_id: UUID) -> list[dict]:
        """Compare incapacidad-related tramites: filed vs reimbursed."""
        incapacidad_tipos = (
            TipoTramite.REEMBOLSO_INCAPACIDAD_EPS,
            TipoTramite.REEMBOLSO_INCAPACIDAD_ARL,
        )
        resultado: list[dict] = []
        for t in self._store.values():
            if t.tenant_id != tenant_id:
                continue
            if t.tipo not in incapacidad_tipos:
                continue
            resultado.append(
                {
                    "tramite_id": str(t.id),
                    "vinculacion_id": str(t.vinculacion_id),
                    "incapacidad_id": str(t.incapacidad_id) if t.incapacidad_id else None,
                    "tipo": t.tipo.value,
                    "entidad": t.entidad,
                    "radicado": t.radicado,
                    "valor_reclamado": str(t.valor_reclamado),
                    "valor_reconocido": str(t.valor_reconocido) if t.valor_reconocido else None,
                    "estado": t.estado.value,
                    "diferencia": str(
                        t.valor_reclamado - t.valor_reconocido
                        if t.valor_reconocido is not None
                        else t.valor_reclamado
                    ),
                }
            )
        return resultado
