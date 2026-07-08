"""Notificaciones — FastAPI router."""
from __future__ import annotations
from typing import Optional
from uuid import UUID, uuid4
from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from ..domain.entities import Notificacion, TipoNotificacion
from ..infrastructure.orm import NotificacionModel

class NotifIn(BaseModel):
    destinatario_id: UUID
    tipo: TipoNotificacion
    mensaje: str
    referencia: Optional[str] = None

class NotifOut(BaseModel):
    id: UUID
    tipo: TipoNotificacion
    mensaje: str
    referencia: Optional[str]
    leida: bool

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

def create_router() -> APIRouter:
    r = APIRouter(tags=["notificaciones"])

    @r.post("/notificaciones", response_model=NotifOut, status_code=201)
    async def crear(body: NotifIn,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        m = NotificacionModel(id=uuid4(), tenant_id=x_tenant_id, destinatario_id=body.destinatario_id, tipo=body.tipo.value, mensaje=body.mensaje, referencia=body.referencia)
        session.add(m)
        await session.commit()
        return NotifOut(id=m.id, tipo=body.tipo, mensaje=body.mensaje, referencia=body.referencia, leida=False)

    @r.get("/notificaciones/pendientes", response_model=list[NotifOut])
    async def pendientes(usuario_id: UUID = Query(...),  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        q = select(NotificacionModel).where(
            NotificacionModel.tenant_id == x_tenant_id,
            NotificacionModel.destinatario_id == usuario_id,
            NotificacionModel.leida.is_(False),
        ).order_by(NotificacionModel.created_at.desc()).limit(50)
        rows = (await session.execute(q)).scalars().all()
        return [NotifOut(id=r.id, tipo=TipoNotificacion(r.tipo), mensaje=r.mensaje, referencia=r.referencia, leida=r.leida) for r in rows]

    @r.patch("/notificaciones/{notif_id}/leer", status_code=204)
    async def marcar_leida(notif_id: UUID,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        row = await session.get(NotificacionModel, notif_id)
        if not row:
            raise HTTPException(404, "Notificación no encontrada")
        row.leida = True
        await session.commit()

    return r
