"""Dotación — FastAPI router."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.dotacion_service import DotacionService
from ..domain.entities import EstadoCumplimiento, EstadoOrden, TipoArticulo
from ..infrastructure.repository import (
    ArticuloRepository, EntregaRepository, OrdenCompraRepository,
    ProveedorRepository, TallaRepository,
)


class ArticuloIn(BaseModel):
    nombre: str = Field(..., max_length=200)
    tipo: TipoArticulo
    tallas_disponibles: list[str]
    activo: bool = True

class ArticuloOut(BaseModel):
    id: UUID
    nombre: str
    tipo: TipoArticulo
    tallas_disponibles: list[str]
    activo: bool

class TallaIn(BaseModel):
    tipo_prenda: str = Field(..., max_length=30)
    talla: str = Field(..., max_length=10)
    fecha_registro: date

class TallaOut(BaseModel):
    id: UUID
    tipo_prenda: str
    talla: str
    fecha_registro: date

class ProveedorIn(BaseModel):
    razon_social: str = Field(..., max_length=200)
    nit: str = Field(..., max_length=20)
    contacto_nombre: Optional[str] = None
    contacto_telefono: Optional[str] = None
    contacto_email: Optional[str] = None

class ProveedorOut(BaseModel):
    id: UUID
    razon_social: str
    nit: str

class LineaIn(BaseModel):
    articulo_id: UUID
    talla: str
    cantidad: int = Field(..., ge=1)
    valor_unitario: Decimal

class OrdenIn(BaseModel):
    proveedor_id: UUID
    lineas: list[LineaIn]

class OrdenOut(BaseModel):
    id: UUID
    proveedor_id: UUID
    estado: EstadoOrden
    valor_total: Decimal

class EntregaIn(BaseModel):
    vinculacion_id: UUID
    articulo_id: UUID
    talla: str
    fecha_entrega: date
    periodo_anual: int = Field(..., ge=1, le=3)
    anio: int

class EntregaOut(BaseModel):
    id: UUID
    vinculacion_id: UUID
    articulo_id: UUID
    talla: str
    fecha_entrega: date
    periodo_anual: int
    anio: int

class CumplimientoOut(BaseModel):
    vinculacion_id: UUID
    anio: int
    entregas_requeridas: int
    entregas_realizadas: int
    estado: EstadoCumplimiento


async def _get_session() -> AsyncSession:  # pragma: no cover
    raise NotImplementedError

async def _get_tenant_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    from .....core.tenant.domain.tenant_context import TenantContext
    ctx = TenantContext.current()
    if ctx and ctx.tenant_id:
        return ctx.tenant_id
    if x_tenant_id is None:
        from fastapi import HTTPException
        raise HTTPException(422, "X-Tenant-Id requerido")
    return UUID(x_tenant_id)

def get_session_dependency():
    return _get_session

def _svc(s: AsyncSession, tid: UUID) -> DotacionService:
    return DotacionService(ArticuloRepository(s), TallaRepository(s), ProveedorRepository(s), OrdenCompraRepository(s), EntregaRepository(s), tid)

def create_router() -> APIRouter:
    r = APIRouter(tags=["dotacion"])

    @r.post("/dotacion/articulos", response_model=ArticuloOut, status_code=201)
    async def crear_articulo(body: ArticuloIn,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        a = await svc.crear_articulo(body.model_dump())
        await session.commit()
        return ArticuloOut(id=a.id, nombre=a.nombre, tipo=a.tipo, tallas_disponibles=a.tallas_disponibles, activo=a.activo)

    @r.get("/dotacion/articulos", response_model=list[ArticuloOut])
    async def listar_articulos(activos: bool = True,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        items = await svc.listar_articulos(activos)
        return [ArticuloOut(id=a.id, nombre=a.nombre, tipo=a.tipo, tallas_disponibles=a.tallas_disponibles, activo=a.activo) for a in items]

    @r.post("/dotacion/tallas/{vinculacion_id}", response_model=list[TallaOut], status_code=201)
    async def registrar_tallas(vinculacion_id: UUID, tallas: list[TallaIn],  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        items = await svc.registrar_tallas(vinculacion_id, [t.model_dump() for t in tallas])
        await session.commit()
        return [TallaOut(id=t.id, tipo_prenda=t.tipo_prenda, talla=t.talla, fecha_registro=t.fecha_registro) for t in items]

    @r.get("/dotacion/tallas/{vinculacion_id}", response_model=list[TallaOut])
    async def obtener_tallas(vinculacion_id: UUID,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        items = await svc.obtener_tallas(vinculacion_id)
        return [TallaOut(id=t.id, tipo_prenda=t.tipo_prenda, talla=t.talla, fecha_registro=t.fecha_registro) for t in items]

    @r.post("/dotacion/proveedores", response_model=ProveedorOut, status_code=201)
    async def crear_proveedor(body: ProveedorIn,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        p = await svc.crear_proveedor(body.model_dump())
        await session.commit()
        return ProveedorOut(id=p.id, razon_social=p.razon_social, nit=p.nit)

    @r.get("/dotacion/proveedores", response_model=list[ProveedorOut])
    async def listar_proveedores( x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        items = await svc.listar_proveedores()
        return [ProveedorOut(id=p.id, razon_social=p.razon_social, nit=p.nit) for p in items]

    @r.post("/dotacion/ordenes", response_model=OrdenOut, status_code=201)
    async def crear_orden(body: OrdenIn,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        o = await svc.crear_orden(body.proveedor_id, [l.model_dump() for l in body.lineas])
        await session.commit()
        return OrdenOut(id=o.id, proveedor_id=o.proveedor_id, estado=o.estado, valor_total=o.valor_total)

    @r.patch("/dotacion/ordenes/{orden_id}/estado")
    async def cambiar_estado_orden(orden_id: UUID, estado: EstadoOrden = Query(...),  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        await svc.cambiar_estado_orden(orden_id, estado)
        await session.commit()
        return {"status": "ok"}

    @r.post("/dotacion/entregas", response_model=EntregaOut, status_code=201)
    async def registrar_entrega(body: EntregaIn,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        e = await svc.registrar_entrega(body.model_dump())
        await session.commit()
        return EntregaOut(id=e.id, vinculacion_id=e.vinculacion_id, articulo_id=e.articulo_id, talla=e.talla, fecha_entrega=e.fecha_entrega, periodo_anual=e.periodo_anual, anio=e.anio)

    @r.get("/dotacion/entregas/{vinculacion_id}", response_model=list[EntregaOut])
    async def listar_entregas(vinculacion_id: UUID, anio: Optional[int] = None,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        items = await svc.listar_entregas(vinculacion_id, anio)
        return [EntregaOut(id=e.id, vinculacion_id=e.vinculacion_id, articulo_id=e.articulo_id, talla=e.talla, fecha_entrega=e.fecha_entrega, periodo_anual=e.periodo_anual, anio=e.anio) for e in items]

    @r.get("/dotacion/cumplimiento/{vinculacion_id}", response_model=CumplimientoOut)
    async def cumplimiento(vinculacion_id: UUID, anio: int = Query(...),  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        c = await svc.obtener_cumplimiento(vinculacion_id, anio)
        return CumplimientoOut(vinculacion_id=c.vinculacion_id, anio=c.anio, entregas_requeridas=c.entregas_requeridas, entregas_realizadas=c.entregas_realizadas, estado=c.estado)

    return r
