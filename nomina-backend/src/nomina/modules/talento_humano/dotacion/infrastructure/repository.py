"""Dotación — SQLAlchemy async repositories."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.entities import (
    Articulo, CumplimientoDotacion, EntregaDotacion, EstadoCumplimiento,
    EstadoOrden, LineaOrdenCompra, OrdenCompra, Proveedor, TallaEmpleado, TipoArticulo,
)
from .orm import (
    ArticuloDotacionModel, EntregaDotacionModel, LineaOrdenCompraModel,
    OrdenCompraModel, ProveedorDotacionModel, TallaEmpleadoModel,
)


class ArticuloRepository:
    def __init__(self, s: AsyncSession):
        self._s = s

    async def save(self, e: Articulo) -> Articulo:
        m = ArticuloDotacionModel(id=e.id, tenant_id=e.tenant_id, nombre=e.nombre, tipo=e.tipo.value, tallas_disponibles=e.tallas_disponibles, activo=e.activo)
        self._s.add(m)
        await self._s.flush()
        return e

    async def listar(self, tenant_id: UUID, activos: bool = True) -> list[Articulo]:
        q = select(ArticuloDotacionModel).where(ArticuloDotacionModel.tenant_id == tenant_id)
        if activos:
            q = q.where(ArticuloDotacionModel.activo.is_(True))
        rows = (await self._s.execute(q)).scalars().all()
        return [Articulo(id=r.id, tenant_id=r.tenant_id, nombre=r.nombre, tipo=TipoArticulo(r.tipo), tallas_disponibles=r.tallas_disponibles, activo=r.activo) for r in rows]


class TallaRepository:
    def __init__(self, s: AsyncSession):
        self._s = s

    async def save(self, e: TallaEmpleado) -> TallaEmpleado:
        m = TallaEmpleadoModel(id=e.id, tenant_id=e.tenant_id, vinculacion_id=e.vinculacion_id, tipo_prenda=e.tipo_prenda, talla=e.talla, fecha_registro=e.fecha_registro)
        self._s.add(m)
        await self._s.flush()
        return e

    async def listar(self, vinculacion_id: UUID) -> list[TallaEmpleado]:
        q = select(TallaEmpleadoModel).where(TallaEmpleadoModel.vinculacion_id == vinculacion_id).order_by(TallaEmpleadoModel.fecha_registro.desc())
        rows = (await self._s.execute(q)).scalars().all()
        return [TallaEmpleado(id=r.id, tenant_id=r.tenant_id, vinculacion_id=r.vinculacion_id, tipo_prenda=r.tipo_prenda, talla=r.talla, fecha_registro=r.fecha_registro) for r in rows]


class ProveedorRepository:
    def __init__(self, s: AsyncSession):
        self._s = s

    async def save(self, e: Proveedor) -> Proveedor:
        m = ProveedorDotacionModel(id=e.id, tenant_id=e.tenant_id, razon_social=e.razon_social, nit=e.nit, contacto_nombre=e.contacto_nombre, contacto_telefono=e.contacto_telefono, contacto_email=e.contacto_email)
        self._s.add(m)
        await self._s.flush()
        return e

    async def listar(self, tenant_id: UUID) -> list[Proveedor]:
        q = select(ProveedorDotacionModel).where(ProveedorDotacionModel.tenant_id == tenant_id)
        rows = (await self._s.execute(q)).scalars().all()
        return [Proveedor(id=r.id, tenant_id=r.tenant_id, razon_social=r.razon_social, nit=r.nit, contacto_nombre=r.contacto_nombre, contacto_telefono=r.contacto_telefono, contacto_email=r.contacto_email) for r in rows]


class OrdenCompraRepository:
    def __init__(self, s: AsyncSession):
        self._s = s

    async def save(self, e: OrdenCompra) -> OrdenCompra:
        m = OrdenCompraModel(id=e.id, tenant_id=e.tenant_id, proveedor_id=e.proveedor_id, estado=e.estado.value)
        self._s.add(m)
        for l in e.lineas:
            lm = LineaOrdenCompraModel(id=l.id, tenant_id=e.tenant_id, orden_id=e.id, articulo_id=l.articulo_id, talla=l.talla, cantidad=l.cantidad, valor_unitario=l.valor_unitario)
            self._s.add(lm)
        await self._s.flush()
        return e

    async def get(self, id: UUID) -> Optional[OrdenCompra]:
        row = await self._s.get(OrdenCompraModel, id)
        if not row:
            return None
        lq = select(LineaOrdenCompraModel).where(LineaOrdenCompraModel.orden_id == id)
        lineas = (await self._s.execute(lq)).scalars().all()
        return OrdenCompra(
            id=row.id, tenant_id=row.tenant_id, proveedor_id=row.proveedor_id,
            estado=EstadoOrden(row.estado),
            lineas=[LineaOrdenCompra(id=l.id, orden_id=l.orden_id, articulo_id=l.articulo_id, talla=l.talla, cantidad=l.cantidad, valor_unitario=l.valor_unitario) for l in lineas],
        )

    async def update_estado(self, id: UUID, estado: EstadoOrden) -> None:
        row = await self._s.get(OrdenCompraModel, id)
        if row:
            row.estado = estado.value
            await self._s.flush()


class EntregaRepository:
    def __init__(self, s: AsyncSession):
        self._s = s

    async def save(self, e: EntregaDotacion) -> EntregaDotacion:
        m = EntregaDotacionModel(
            id=e.id, tenant_id=e.tenant_id, vinculacion_id=e.vinculacion_id,
            articulo_id=e.articulo_id, talla=e.talla, fecha_entrega=e.fecha_entrega,
            periodo_anual=e.periodo_anual, anio=e.anio, constancia_key=e.constancia_key,
            rechazada=e.rechazada, motivo_rechazo=e.motivo_rechazo,
        )
        self._s.add(m)
        await self._s.flush()
        return e

    async def listar(self, vinculacion_id: UUID, anio: Optional[int] = None) -> list[EntregaDotacion]:
        q = select(EntregaDotacionModel).where(EntregaDotacionModel.vinculacion_id == vinculacion_id)
        if anio:
            q = q.where(EntregaDotacionModel.anio == anio)
        q = q.order_by(EntregaDotacionModel.fecha_entrega.desc())
        rows = (await self._s.execute(q)).scalars().all()
        return [EntregaDotacion(
            id=r.id, tenant_id=r.tenant_id, vinculacion_id=r.vinculacion_id,
            articulo_id=r.articulo_id, talla=r.talla, fecha_entrega=r.fecha_entrega,
            periodo_anual=r.periodo_anual, anio=r.anio, constancia_key=r.constancia_key,
            rechazada=r.rechazada, motivo_rechazo=r.motivo_rechazo,
        ) for r in rows]

    async def contar_entregas_anio(self, vinculacion_id: UUID, anio: int) -> int:
        q = select(func.count()).select_from(EntregaDotacionModel).where(
            EntregaDotacionModel.vinculacion_id == vinculacion_id,
            EntregaDotacionModel.anio == anio,
            EntregaDotacionModel.rechazada.is_(False),
        )
        return (await self._s.execute(q)).scalar() or 0
