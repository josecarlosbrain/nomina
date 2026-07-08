"""Manuales de Funciones — FastAPI router."""
from __future__ import annotations

from datetime import date
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.manual_service import ManualFuncionesService
from ..domain.entities import NivelDominioRequerido, TipoExperienciaReq
from ..infrastructure.repository import ManualRepository


class FuncionIn(BaseModel):
    descripcion: str
    orden: int

class CompCargoIn(BaseModel):
    competencia_id: UUID
    nivel_dominio: NivelDominioRequerido

class ManualIn(BaseModel):
    proposito: str
    funciones_esenciales: list[FuncionIn] = []
    contribuciones: Optional[str] = None
    conocimientos_basicos: Optional[str] = None
    conocimientos_esenciales: Optional[str] = None
    codigo_dafp: Optional[str] = None
    denominacion_dafp: Optional[str] = None
    grado: Optional[str] = None
    nivel_jerarquico: Optional[str] = None

class ManualOut(BaseModel):
    id: UUID
    cargo_id: UUID
    version: int
    proposito: str
    es_borrador: bool
    vigencia_desde: Optional[date]
    codigo_dafp: Optional[str]

class RequisitoIn(BaseModel):
    nivel_educativo_minimo_id: UUID
    areas_conocimiento: list[str] = []
    experiencia_minima_meses: int = 0
    tipo_experiencia: TipoExperienciaReq = TipoExperienciaReq.CUALQUIERA

class EquivalenciaIn(BaseModel):
    descripcion: str
    meses_experiencia: int
    tipo_experiencia: TipoExperienciaReq
    nivel_educativo_equivalente_id: UUID

class PublicarIn(BaseModel):
    es_sector_publico: bool
    acto_tipo: Optional[str] = None
    acto_numero: Optional[str] = None
    acto_fecha: Optional[date] = None

class DiffOut(BaseModel):
    version_a: int
    version_b: int
    campos_modificados: list[dict]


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

def _svc(s: AsyncSession, tid: UUID) -> ManualFuncionesService:
    return ManualFuncionesService(ManualRepository(s), tid)

def create_router() -> APIRouter:
    r = APIRouter(tags=["manuales-funciones"])

    @r.post("/manuales-funciones/{cargo_id}", response_model=ManualOut, status_code=201)
    async def crear(cargo_id: UUID, body: ManualIn,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        data = body.model_dump()
        data["funciones_esenciales"] = [f.model_dump() for f in body.funciones_esenciales]
        m = await svc.crear_manual(cargo_id, data)
        await session.commit()
        return _out(m)

    @r.get("/manuales-funciones/{cargo_id}/vigente", response_model=ManualOut | None)
    async def vigente(cargo_id: UUID,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        m = await svc.obtener_vigente(cargo_id)
        return _out(m) if m else None

    @r.get("/manuales-funciones/{cargo_id}/versiones", response_model=list[ManualOut])
    async def versiones(cargo_id: UUID,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        items = await svc.listar_versiones(cargo_id)
        return [_out(m) for m in items]

    @r.post("/manuales-funciones/{manual_id}/competencias", status_code=201)
    async def asignar_competencias(manual_id: UUID, competencias: list[CompCargoIn],  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        await svc.asignar_competencias(manual_id, [c.model_dump() for c in competencias])
        await session.commit()
        return {"status": "ok"}

    @r.post("/manuales-funciones/{manual_id}/requisitos", status_code=201)
    async def definir_requisitos(manual_id: UUID, requisito: RequisitoIn, equivalencias: list[EquivalenciaIn] = [],  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        await svc.definir_requisitos(manual_id, requisito.model_dump(), [e.model_dump() for e in equivalencias] if equivalencias else None)
        await session.commit()
        return {"status": "ok"}

    @r.post("/manuales-funciones/{manual_id}/publicar", response_model=ManualOut)
    async def publicar(manual_id: UUID, body: PublicarIn,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        try:
            m = await svc.publicar(manual_id, es_sector_publico=body.es_sector_publico, acto_tipo=body.acto_tipo, acto_numero=body.acto_numero, acto_fecha=body.acto_fecha)
        except ValueError as e:
            raise HTTPException(400, str(e))
        await session.commit()
        return _out(m)

    @r.get("/manuales-funciones/comparar", response_model=DiffOut)
    async def comparar(version_a_id: UUID = Query(...), version_b_id: UUID = Query(...),  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        try:
            diff = await svc.comparar_versiones(version_a_id, version_b_id)
        except ValueError as e:
            raise HTTPException(404, str(e))
        return DiffOut(version_a=diff.version_a, version_b=diff.version_b, campos_modificados=[{"campo": c.campo, "valor_anterior": c.valor_anterior, "valor_nuevo": c.valor_nuevo} for c in diff.campos_modificados])

    @r.delete("/manuales-funciones/{manual_id}", status_code=204)
    async def eliminar_borrador(manual_id: UUID,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        deleted = await svc.eliminar_borrador(manual_id)
        if not deleted:
            raise HTTPException(400, "Solo se pueden eliminar borradores")
        await session.commit()

    return r

def _out(m):
    return ManualOut(id=m.id, cargo_id=m.cargo_id, version=m.version, proposito=m.proposito, es_borrador=m.es_borrador, vigencia_desde=m.vigencia_desde, codigo_dafp=m.codigo_dafp)
