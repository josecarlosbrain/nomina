"""M32 --- Router /novedades."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.novedad_service import NovedadService
from ..domain.novedad import EstadoNovedad, NovedadError, TipoNovedad


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class NovedadIn(BaseModel):
    vinculacion_id: UUID | None = None
    tipo: TipoNovedad
    descripcion: str
    periodo_origen_id: UUID
    valor: Decimal | None = None
    fecha_efectiva: date | None = None
    creado_por: str = "sistema"


class RechazarIn(BaseModel):
    motivo: str


class ArrastrarIn(BaseModel):
    periodo_origen_id: UUID
    periodo_destino_id: UUID


class NovedadOut(BaseModel):
    id: UUID
    tenant_id: UUID
    vinculacion_id: UUID | None
    tipo: str
    descripcion: str
    periodo_origen_id: UUID
    periodo_aplicacion_id: UUID | None
    estado: str
    valor: Decimal | None
    fecha_efectiva: date | None
    creado_por: str
    creado_at: datetime
    aplicado_at: datetime | None
    motivo_rechazo: str | None


class ArrastrarOut(BaseModel):
    periodo_origen_id: UUID
    periodo_destino_id: UUID
    cantidad_arrastradas: int


class ResumenOut(BaseModel):
    periodo_id: str
    total: int
    por_tipo: dict[str, int]
    por_estado: dict[str, int]


# ---------------------------------------------------------------------------
# In-memory store (no ORM for this module)
# ---------------------------------------------------------------------------

_service = NovedadService()


# ---------------------------------------------------------------------------
# Dependencies
# ---------------------------------------------------------------------------

async def _get_session() -> AsyncSession:  # pragma: no cover --- overridden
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
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "X-Tenant-Id invalido")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _to_out(n) -> NovedadOut:
    return NovedadOut(
        id=n.id,
        tenant_id=n.tenant_id,
        vinculacion_id=n.vinculacion_id,
        tipo=n.tipo.value,
        descripcion=n.descripcion,
        periodo_origen_id=n.periodo_origen_id,
        periodo_aplicacion_id=n.periodo_aplicacion_id,
        estado=n.estado.value,
        valor=n.valor,
        fecha_efectiva=n.fecha_efectiva,
        creado_por=n.creado_por,
        creado_at=n.creado_at,
        aplicado_at=n.aplicado_at,
        motivo_rechazo=n.motivo_rechazo,
    )


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

def create_router() -> APIRouter:
    router = APIRouter(prefix="/novedades", tags=["novedades"])

    @router.post("/", response_model=NovedadOut, status_code=status.HTTP_201_CREATED)
    async def registrar(
        body: NovedadIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> NovedadOut:
        novedad = _service.registrar(
            tenant_id=tenant_id,
            vinculacion_id=body.vinculacion_id,
            tipo=body.tipo,
            descripcion=body.descripcion,
            periodo_origen_id=body.periodo_origen_id,
            valor=body.valor,
            fecha_efectiva=body.fecha_efectiva,
            creado_por=body.creado_por,
        )
        return _to_out(novedad)

    @router.get("/", response_model=list[NovedadOut])
    async def listar(
        periodo_id: UUID | None = Query(default=None),
        estado: EstadoNovedad | None = Query(default=None),
        tipo: TipoNovedad | None = Query(default=None),
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> list[NovedadOut]:
        novedades = _service.listar(
            tenant_id=tenant_id,
            periodo_id=periodo_id,
            estado=estado,
            tipo=tipo,
        )
        return [_to_out(n) for n in novedades]

    @router.post("/{novedad_id}/aplicar", response_model=NovedadOut)
    async def aplicar(
        novedad_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> NovedadOut:
        try:
            novedad = _service.aplicar(novedad_id)
        except NovedadError as exc:
            raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
        return _to_out(novedad)

    @router.post("/{novedad_id}/rechazar", response_model=NovedadOut)
    async def rechazar(
        novedad_id: UUID,
        body: RechazarIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> NovedadOut:
        try:
            novedad = _service.rechazar(novedad_id, body.motivo)
        except NovedadError as exc:
            raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
        return _to_out(novedad)

    @router.post("/arrastrar", response_model=ArrastrarOut)
    async def arrastrar(
        body: ArrastrarIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> ArrastrarOut:
        count = _service.arrastrar_pendientes(
            periodo_origen_id=body.periodo_origen_id,
            periodo_destino_id=body.periodo_destino_id,
        )
        return ArrastrarOut(
            periodo_origen_id=body.periodo_origen_id,
            periodo_destino_id=body.periodo_destino_id,
            cantidad_arrastradas=count,
        )

    @router.get("/resumen", response_model=ResumenOut)
    async def resumen(
        periodo_id: UUID = Query(...),
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> ResumenOut:
        data = _service.resumen(periodo_id)
        return ResumenOut(**data)

    # === Suspensiones y licencias (persisten en tabla novedad para pre-nómina) ===

    class SuspensionIn(BaseModel):
        vinculacion_id: UUID
        periodo_id: UUID
        tipo: str  # SUSPENSION, LICENCIA_NO_REMUNERADA, AUSENCIA
        dias: int
        descripcion: str = ""
        metadata_json: dict | None = None

    class SuspensionOut(BaseModel):
        id: UUID
        vinculacion_id: UUID
        periodo_id: UUID
        tipo: str
        estado: str
        dias: int
        descripcion: str

    @router.post("/suspensiones", response_model=SuspensionOut, status_code=status.HTTP_201_CREATED)
    async def registrar_suspension(
        body: SuspensionIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        """Registra suspensión, licencia no remunerada o ausencia.
        Se persiste en tabla novedad y se descuenta de la pre-nómina."""
        from uuid import uuid4
        from ..infrastructure.orm import NovedadModel

        if body.tipo not in ("SUSPENSION", "LICENCIA_NO_REMUNERADA", "AUSENCIA"):
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY,
                "tipo debe ser SUSPENSION, LICENCIA_NO_REMUNERADA o AUSENCIA")
        if body.dias <= 0:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "dias debe ser positivo")

        row = NovedadModel(
            id=uuid4(),
            tenant_id=tenant_id,
            vinculacion_id=body.vinculacion_id,
            periodo_id=body.periodo_id,
            tipo=body.tipo,
            estado="APLICADA",
            dias=body.dias,
            descripcion=body.descripcion,
            metadata_json=body.metadata_json or {},
        )
        session.add(row)
        await session.commit()

        return SuspensionOut(
            id=row.id, vinculacion_id=row.vinculacion_id,
            periodo_id=body.periodo_id, tipo=row.tipo,
            estado=row.estado, dias=row.dias,
            descripcion=row.descripcion or "",
        )

    @router.get("/suspensiones", response_model=list[SuspensionOut])
    async def listar_suspensiones(
        periodo_id: UUID | None = Query(default=None),
        vinculacion_id: UUID | None = Query(default=None),
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        """Lista suspensiones, licencias y ausencias."""
        from sqlalchemy import select as _sel
        from ..infrastructure.orm import NovedadModel

        stmt = _sel(NovedadModel).where(
            NovedadModel.tenant_id == tenant_id,
            NovedadModel.tipo.in_(["SUSPENSION", "LICENCIA_NO_REMUNERADA", "AUSENCIA"]),
        )
        if periodo_id:
            stmt = stmt.where(NovedadModel.periodo_id == periodo_id)
        if vinculacion_id:
            stmt = stmt.where(NovedadModel.vinculacion_id == vinculacion_id)
        stmt = stmt.order_by(NovedadModel.created_at.desc())

        rows = (await session.execute(stmt)).scalars().all()
        return [SuspensionOut(
            id=r.id, vinculacion_id=r.vinculacion_id,
            periodo_id=r.periodo_id, tipo=r.tipo,
            estado=r.estado, dias=r.dias or 0,
            descripcion=r.descripcion or "",
        ) for r in rows]

    @router.delete("/suspensiones/{novedad_id}", status_code=status.HTTP_204_NO_CONTENT)
    async def eliminar_suspension(
        novedad_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        from ..infrastructure.orm import NovedadModel
        row = await session.get(NovedadModel, novedad_id)
        if row is None or row.tenant_id != tenant_id:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "novedad no encontrada")
        await session.delete(row)
        await session.commit()

    # === Horas extras (persisten en tabla novedad para pre-nómina) ===

    class HorasExtrasIn(BaseModel):
        vinculacion_id: UUID
        periodo_id: UUID
        horas_extras_diurnas: float = 0
        horas_extras_nocturnas: float = 0
        horas_extras_dom_diurnas: float = 0
        horas_extras_dom_nocturnas: float = 0

    @router.post("/horas-extras", response_model=SuspensionOut, status_code=status.HTTP_201_CREATED)
    async def registrar_horas_extras(
        body: HorasExtrasIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        """Registra horas extras del periodo. Se inyectan en la pre-nómina."""
        from uuid import uuid4
        from ..infrastructure.orm import NovedadModel

        row = NovedadModel(
            id=uuid4(),
            tenant_id=tenant_id,
            vinculacion_id=body.vinculacion_id,
            periodo_id=body.periodo_id,
            tipo="HORAS_EXTRAS",
            estado="APLICADA",
            dias=0,
            descripcion="Horas extras del periodo",
            metadata_json={
                "horas_extras_diurnas": body.horas_extras_diurnas,
                "horas_extras_nocturnas": body.horas_extras_nocturnas,
                "horas_extras_dom_diurnas": body.horas_extras_dom_diurnas,
                "horas_extras_dom_nocturnas": body.horas_extras_dom_nocturnas,
            },
        )
        session.add(row)
        await session.commit()

        return SuspensionOut(
            id=row.id, vinculacion_id=row.vinculacion_id,
            periodo_id=body.periodo_id, tipo="HORAS_EXTRAS",
            estado="APLICADA", dias=0, descripcion="Horas extras",
        )

    return router


get_session_dependency = _get_session
get_tenant_dependency = _get_tenant_id
