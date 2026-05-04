"""M32 --- Servicio de Novedades Pendientes."""
from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from ..domain.novedad import EstadoNovedad, Novedad, NovedadError, TipoNovedad


class NovedadService:

    def __init__(self) -> None:
        self._store: dict[UUID, Novedad] = {}

    # ------------------------------------------------------------------
    # Commands
    # ------------------------------------------------------------------

    def registrar(
        self,
        tenant_id: UUID,
        vinculacion_id: UUID | None,
        tipo: TipoNovedad,
        descripcion: str,
        periodo_origen_id: UUID,
        valor: Decimal | None = None,
        fecha_efectiva: date | None = None,
        creado_por: str = "sistema",
    ) -> Novedad:
        novedad = Novedad(
            id=uuid4(),
            tenant_id=tenant_id,
            vinculacion_id=vinculacion_id,
            tipo=tipo,
            descripcion=descripcion,
            periodo_origen_id=periodo_origen_id,
            periodo_aplicacion_id=periodo_origen_id,
            estado=EstadoNovedad.PENDIENTE,
            valor=valor,
            fecha_efectiva=fecha_efectiva,
            creado_por=creado_por,
            creado_at=datetime.utcnow(),
        )
        self._store[novedad.id] = novedad
        return novedad

    def aplicar(self, novedad_id: UUID) -> Novedad:
        novedad = self._store.get(novedad_id)
        if novedad is None:
            raise NovedadError("Novedad no encontrada")
        novedad.aplicar()
        novedad.aplicado_at = datetime.utcnow()
        return novedad

    def rechazar(self, novedad_id: UUID, motivo: str) -> Novedad:
        novedad = self._store.get(novedad_id)
        if novedad is None:
            raise NovedadError("Novedad no encontrada")
        novedad.rechazar(motivo)
        return novedad

    def arrastrar_pendientes(
        self,
        periodo_origen_id: UUID,
        periodo_destino_id: UUID,
    ) -> int:
        """Carry over all pending novelties from one period to the next.

        Returns the number of novelties carried over.
        """
        count = 0
        for novedad in self._store.values():
            if (
                novedad.periodo_aplicacion_id == periodo_origen_id
                and novedad.estado == EstadoNovedad.PENDIENTE
            ):
                novedad.diferir(periodo_destino_id)
                count += 1
        return count

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def pendientes_periodo(self, periodo_id: UUID) -> list[Novedad]:
        return [
            n
            for n in self._store.values()
            if n.periodo_aplicacion_id == periodo_id
            and n.estado == EstadoNovedad.PENDIENTE
        ]

    def listar(
        self,
        tenant_id: UUID,
        periodo_id: UUID | None = None,
        estado: EstadoNovedad | None = None,
        tipo: TipoNovedad | None = None,
    ) -> list[Novedad]:
        resultado: list[Novedad] = []
        for n in self._store.values():
            if n.tenant_id != tenant_id:
                continue
            if periodo_id is not None and n.periodo_aplicacion_id != periodo_id:
                continue
            if estado is not None and n.estado != estado:
                continue
            if tipo is not None and n.tipo != tipo:
                continue
            resultado.append(n)
        return resultado

    def resumen(self, periodo_id: UUID) -> dict:
        """Returns counts grouped by tipo and estado for a given period."""
        por_tipo: dict[str, int] = defaultdict(int)
        por_estado: dict[str, int] = defaultdict(int)
        total = 0

        for n in self._store.values():
            if n.periodo_aplicacion_id != periodo_id:
                continue
            por_tipo[n.tipo.value] += 1
            por_estado[n.estado.value] += 1
            total += 1

        return {
            "periodo_id": str(periodo_id),
            "total": total,
            "por_tipo": dict(por_tipo),
            "por_estado": dict(por_estado),
        }
