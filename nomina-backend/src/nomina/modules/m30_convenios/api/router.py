"""M30 — Router /convenios: servicios con descuento en nómina."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..infrastructure.orm import (
    ConvenioModel,
    ConvenioRepository,
    SuscripcionConvenioModel,
    SuscripcionRepository,
)


# ----- Schemas -----

class ConvenioIn(BaseModel):
    nombre: str
    proveedor: str
    descripcion: str = ""
    valor_cuota: float
    periodicidad: str = "MENSUAL"


class ConvenioOut(BaseModel):
    id: UUID
    nombre: str
    proveedor: str
    descripcion: str
    valor_cuota: float
    periodicidad: str
    estado: str
    fecha_creacion: date
    suscritos: int = 0


class ConvenioUpdateIn(BaseModel):
    nombre: str | None = None
    proveedor: str | None = None
    descripcion: str | None = None
    valor_cuota: float | None = None
    periodicidad: str | None = None
    estado: str | None = None


class SuscripcionIn(BaseModel):
    vinculacion_id: UUID
    fecha_inicio: date


class SuscripcionOut(BaseModel):
    id: UUID
    convenio_id: UUID
    vinculacion_id: UUID
    estado: str
    fecha_inicio: date
    fecha_fin: date | None


class CambioEstadoSuscripcionIn(BaseModel):
    estado: str  # ACTIVA, SUSPENDIDA, CANCELADA
    fecha_fin: date | None = None


# ----- Deps -----

async def _get_session() -> AsyncSession:  # pragma: no cover
    raise NotImplementedError


async def _get_tenant_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    from ....core.tenant.domain.tenant_context import TenantContext
    ctx = TenantContext.current()
    if ctx is not None and ctx.tenant_id is not None:
        return ctx.tenant_id
    if x_tenant_id is None:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "X-Tenant-Id requerido")
    try:
        return UUID(x_tenant_id)
    except ValueError:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "X-Tenant-Id inválido")


# ----- Helpers -----

async def _convenio_out(row: ConvenioModel, subs_repo: SuscripcionRepository) -> ConvenioOut:
    count = await subs_repo.count_activas(row.id)
    return ConvenioOut(
        id=row.id,
        nombre=row.nombre,
        proveedor=row.proveedor,
        descripcion=row.descripcion,
        valor_cuota=float(row.valor_cuota),
        periodicidad=row.periodicidad,
        estado=row.estado,
        fecha_creacion=row.fecha_creacion,
        suscritos=count,
    )


def _suscripcion_out(row: SuscripcionConvenioModel) -> SuscripcionOut:
    return SuscripcionOut(
        id=row.id,
        convenio_id=row.convenio_id,
        vinculacion_id=row.vinculacion_id,
        estado=row.estado,
        fecha_inicio=row.fecha_inicio,
        fecha_fin=row.fecha_fin,
    )


# ----- Router -----

def create_router() -> APIRouter:
    router = APIRouter(prefix="/convenios", tags=["convenios"])

    # === Convenios CRUD ===

    @router.get("", response_model=list[ConvenioOut])
    async def listar_convenios(
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = ConvenioRepository(session, tenant_id)
        subs_repo = SuscripcionRepository(session, tenant_id)
        rows = await repo.list_all()
        return [await _convenio_out(r, subs_repo) for r in rows]

    @router.post("", response_model=ConvenioOut, status_code=status.HTTP_201_CREATED)
    async def crear_convenio(
        body: ConvenioIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = ConvenioRepository(session, tenant_id)
        subs_repo = SuscripcionRepository(session, tenant_id)
        try:
            row = await repo.add(
                nombre=body.nombre,
                proveedor=body.proveedor,
                descripcion=body.descripcion,
                valor_cuota=Decimal(str(body.valor_cuota)),
                periodicidad=body.periodicidad,
                estado="ACTIVO",
                fecha_creacion=date.today(),
            )
        except Exception as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))
        await session.commit()
        return await _convenio_out(row, subs_repo)

    @router.get("/{convenio_id}", response_model=ConvenioOut)
    async def obtener_convenio(
        convenio_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = ConvenioRepository(session, tenant_id)
        subs_repo = SuscripcionRepository(session, tenant_id)
        row = await repo.get(convenio_id)
        if row is None or row.tenant_id != tenant_id:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "convenio no encontrado")
        return await _convenio_out(row, subs_repo)

    @router.patch("/{convenio_id}", response_model=ConvenioOut)
    async def actualizar_convenio(
        convenio_id: UUID,
        body: ConvenioUpdateIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = ConvenioRepository(session, tenant_id)
        subs_repo = SuscripcionRepository(session, tenant_id)
        updates = {k: (Decimal(str(v)) if k == "valor_cuota" else v) for k, v in body.model_dump(exclude_none=True).items()}
        row = await repo.update(convenio_id, **updates)
        if row is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "convenio no encontrado")
        await session.commit()
        return await _convenio_out(row, subs_repo)

    # === Suscripciones ===

    @router.get("/{convenio_id}/suscripciones", response_model=list[SuscripcionOut])
    async def listar_suscripciones(
        convenio_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        subs_repo = SuscripcionRepository(session, tenant_id)
        rows = await subs_repo.list_by_convenio(convenio_id)
        return [_suscripcion_out(r) for r in rows]

    @router.post("/{convenio_id}/suscripciones", response_model=SuscripcionOut, status_code=status.HTTP_201_CREATED)
    async def suscribir_empleado(
        convenio_id: UUID,
        body: SuscripcionIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        # Verificar convenio existe y está activo
        conv_repo = ConvenioRepository(session, tenant_id)
        conv = await conv_repo.get(convenio_id)
        if conv is None or conv.tenant_id != tenant_id:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "convenio no encontrado")
        if conv.estado != "ACTIVO":
            raise HTTPException(status.HTTP_409_CONFLICT, "convenio no está activo")

        subs_repo = SuscripcionRepository(session, tenant_id)
        # Verificar que no tenga suscripción activa al mismo convenio
        existing = await subs_repo.list_by_convenio(convenio_id)
        for s in existing:
            if s.vinculacion_id == body.vinculacion_id and s.estado == "ACTIVA":
                raise HTTPException(status.HTTP_409_CONFLICT, "empleado ya tiene suscripción activa a este convenio")

        row = await subs_repo.add(
            convenio_id=convenio_id,
            vinculacion_id=body.vinculacion_id,
            estado="ACTIVA",
            fecha_inicio=body.fecha_inicio,
        )
        await session.commit()
        return _suscripcion_out(row)

    @router.patch("/{convenio_id}/suscripciones/{suscripcion_id}", response_model=SuscripcionOut)
    async def cambiar_estado_suscripcion(
        convenio_id: UUID,
        suscripcion_id: UUID,
        body: CambioEstadoSuscripcionIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        subs_repo = SuscripcionRepository(session, tenant_id)
        row = await subs_repo.cambiar_estado(
            suscripcion_id, body.estado, body.fecha_fin
        )
        if row is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "suscripción no encontrada")
        await session.commit()
        return _suscripcion_out(row)

    return router


get_session_dependency = _get_session
