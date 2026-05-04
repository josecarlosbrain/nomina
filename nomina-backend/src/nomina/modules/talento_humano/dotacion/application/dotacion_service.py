"""Control de Dotación — application service."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4

from ..domain.entities import (
    Articulo, CumplimientoDotacion, EntregaDotacion, EstadoCumplimiento,
    EstadoOrden, LineaOrdenCompra, OrdenCompra, Proveedor, TallaEmpleado, TipoArticulo,
)
from ..infrastructure.repository import (
    ArticuloRepository, EntregaRepository, OrdenCompraRepository,
    ProveedorRepository, TallaRepository,
)


class DotacionService:
    def __init__(
        self,
        art_repo: ArticuloRepository,
        talla_repo: TallaRepository,
        prov_repo: ProveedorRepository,
        orden_repo: OrdenCompraRepository,
        entrega_repo: EntregaRepository,
        tenant_id: UUID,
    ):
        self._art = art_repo
        self._talla = talla_repo
        self._prov = prov_repo
        self._orden = orden_repo
        self._entrega = entrega_repo
        self._tid = tenant_id

    # ── Catálogo ───────────────────────────────────────────────

    async def crear_articulo(self, data: dict) -> Articulo:
        entity = Articulo(id=uuid4(), tenant_id=self._tid, **data)
        return await self._art.save(entity)

    async def listar_articulos(self, activos: bool = True) -> list[Articulo]:
        return await self._art.listar(self._tid, activos)

    # ── Tallas ─────────────────────────────────────────────────

    async def registrar_tallas(self, vinculacion_id: UUID, tallas: list[dict]) -> list[TallaEmpleado]:
        results = []
        for t in tallas:
            entity = TallaEmpleado(id=uuid4(), tenant_id=self._tid, vinculacion_id=vinculacion_id, **t)
            results.append(await self._talla.save(entity))
        return results

    async def obtener_tallas(self, vinculacion_id: UUID) -> list[TallaEmpleado]:
        return await self._talla.listar(vinculacion_id)

    # ── Proveedores ────────────────────────────────────────────

    async def crear_proveedor(self, data: dict) -> Proveedor:
        entity = Proveedor(id=uuid4(), tenant_id=self._tid, **data)
        return await self._prov.save(entity)

    async def listar_proveedores(self) -> list[Proveedor]:
        return await self._prov.listar(self._tid)

    # ── Órdenes de Compra ──────────────────────────────────────

    async def crear_orden(self, proveedor_id: UUID, lineas: list[dict]) -> OrdenCompra:
        order_lineas = [
            LineaOrdenCompra(id=uuid4(), orden_id=uuid4(), articulo_id=l["articulo_id"],
                             talla=l["talla"], cantidad=l["cantidad"], valor_unitario=Decimal(str(l["valor_unitario"])))
            for l in lineas
        ]
        oid = uuid4()
        for ll in order_lineas:
            ll.orden_id = oid
        entity = OrdenCompra(id=oid, tenant_id=self._tid, proveedor_id=proveedor_id, lineas=order_lineas)
        return await self._orden.save(entity)

    async def cambiar_estado_orden(self, orden_id: UUID, estado: EstadoOrden) -> None:
        await self._orden.update_estado(orden_id, estado)

    # ── Entregas ───────────────────────────────────────────────

    async def registrar_entrega(self, data: dict) -> EntregaDotacion:
        entity = EntregaDotacion(id=uuid4(), tenant_id=self._tid, **data)
        return await self._entrega.save(entity)

    async def listar_entregas(self, vinculacion_id: UUID, anio: Optional[int] = None) -> list[EntregaDotacion]:
        return await self._entrega.listar(vinculacion_id, anio)

    # ── Cumplimiento Legal ─────────────────────────────────────

    async def obtener_cumplimiento(self, vinculacion_id: UUID, anio: int) -> CumplimientoDotacion:
        realizadas = await self._entrega.contar_entregas_anio(vinculacion_id, anio)
        hoy = date.today()
        if realizadas >= 3:
            estado = EstadoCumplimiento.AL_DIA
        elif hoy.month in (3, 7, 11):
            estado = EstadoCumplimiento.PROXIMA
        elif realizadas < _entregas_esperadas(hoy):
            estado = EstadoCumplimiento.VENCIDA
        else:
            estado = EstadoCumplimiento.AL_DIA

        return CumplimientoDotacion(
            vinculacion_id=vinculacion_id, anio=anio,
            entregas_requeridas=3, entregas_realizadas=realizadas,
            estado=estado,
        )


def _entregas_esperadas(hoy: date) -> int:
    if hoy.month >= 12:
        return 3
    elif hoy.month >= 8:
        return 2
    elif hoy.month >= 4:
        return 1
    return 0
