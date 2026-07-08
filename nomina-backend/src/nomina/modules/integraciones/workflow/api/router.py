"""Workflow — FastAPI router."""
from __future__ import annotations
from uuid import UUID, uuid4
from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..domain.entities import WorkflowDefinicion, WorkflowEstado, WorkflowInstancia, WorkflowTransicion
from ..infrastructure.orm import WorkflowDefinicionModel, WorkflowInstanciaModel

class EstadoIn(BaseModel):
    nombre: str
    es_inicial: bool = False
    es_final: bool = False

class TransicionIn(BaseModel):
    desde: str
    hacia: str
    condicion: str | None = None
    responsable_rol: str | None = None

class WfDefIn(BaseModel):
    nombre: str = Field(..., max_length=200)
    entidad_tipo: str = Field(..., max_length=50)
    estados: list[EstadoIn]
    transiciones: list[TransicionIn]

class WfDefOut(BaseModel):
    id: UUID
    nombre: str
    entidad_tipo: str

class WfInstOut(BaseModel):
    id: UUID
    entidad_tipo: str
    entidad_id: UUID
    estado_actual: str

async def _get_session() -> AsyncSession:  # pragma: no cover
    raise NotImplementedError

async def _get_tenant_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    from .....core.tenant.domain.tenant_context import TenantContext
    ctx = TenantContext.current()
    if ctx and ctx.tenant_id:
        return ctx.tenant_id
    if x_tenant_id is None:
        raise HTTPException(422, "X-Tenant-Id requerido")
    return UUID(x_tenant_id)

def get_session_dependency():
    return _get_session

def create_router() -> APIRouter:
    r = APIRouter(tags=["workflow"])

    @r.post("/workflow/definiciones", response_model=WfDefOut, status_code=201)
    async def crear_definicion(body: WfDefIn, x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        wf = WorkflowDefinicion(
            id=uuid4(), tenant_id=x_tenant_id, nombre=body.nombre, entidad_tipo=body.entidad_tipo,
            estados=[WorkflowEstado(**e.model_dump()) for e in body.estados],
            transiciones=[WorkflowTransicion(**t.model_dump()) for t in body.transiciones],
        )
        errores = wf.validar()
        if errores:
            raise HTTPException(400, detail=errores)
        m = WorkflowDefinicionModel(
            id=wf.id, tenant_id=wf.tenant_id, nombre=wf.nombre, entidad_tipo=wf.entidad_tipo,
            estados=[{"nombre": e.nombre, "es_inicial": e.es_inicial, "es_final": e.es_final} for e in wf.estados],
            transiciones=[{"desde": t.desde, "hacia": t.hacia, "condicion": t.condicion, "responsable_rol": t.responsable_rol} for t in wf.transiciones],
        )
        session.add(m)
        await session.commit()
        return WfDefOut(id=wf.id, nombre=wf.nombre, entidad_tipo=wf.entidad_tipo)

    @r.get("/workflow/definiciones", response_model=list[WfDefOut])
    async def listar(x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        q = select(WorkflowDefinicionModel).where(WorkflowDefinicionModel.tenant_id == x_tenant_id)
        rows = (await session.execute(q)).scalars().all()
        return [WfDefOut(id=r.id, nombre=r.nombre, entidad_tipo=r.entidad_tipo) for r in rows]

    @r.post("/workflow/instanciar/{definicion_id}", response_model=WfInstOut, status_code=201)
    async def instanciar(definicion_id: UUID, entidad_tipo: str, entidad_id: UUID, x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        defn = await session.get(WorkflowDefinicionModel, definicion_id)
        if not defn:
            raise HTTPException(404, "Definición no encontrada")
        estados = defn.estados
        inicial = next((e["nombre"] for e in estados if e.get("es_inicial")), estados[0]["nombre"] if estados else "inicio")
        m = WorkflowInstanciaModel(
            id=uuid4(), tenant_id=x_tenant_id, definicion_id=definicion_id,
            entidad_tipo=entidad_tipo, entidad_id=entidad_id, estado_actual=inicial, historial=[],
        )
        session.add(m)
        await session.commit()
        return WfInstOut(id=m.id, entidad_tipo=m.entidad_tipo, entidad_id=m.entidad_id, estado_actual=m.estado_actual)

    return r
