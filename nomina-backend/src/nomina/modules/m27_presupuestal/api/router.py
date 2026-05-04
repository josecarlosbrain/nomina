"""M27 — Router /presupuestal."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.presupuestal_service import (
    EjecucionRubro,
    PresupuestalService,
    SolicitudCDPNomina,
)
from ..domain.presupuestal import (
    PresupuestalError,
    RubroPresupuestal,
    SaldoInsuficienteError,
)


# ---------------------------------------------------------------------------
# Module-level singleton (stateful in-memory)
# ---------------------------------------------------------------------------

_presupuestal_svc = PresupuestalService()


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class RubroIn(BaseModel):
    codigo: str
    nombre: str
    apropiacion_inicial: Decimal


class RubroOut(BaseModel):
    codigo: str
    nombre: str
    apropiacion_vigente: Decimal
    comprometido: Decimal
    obligado: Decimal
    pagado: Decimal
    disponible: Decimal


class CDPIn(BaseModel):
    vigencia: int
    rubro_codigo: str
    valor_estimado: Decimal
    periodo_nomina: str
    fecha: date


class CDPOut(BaseModel):
    id: UUID
    numero: str
    rubro_codigo: str
    valor: Decimal
    estado: str


class RPIn(BaseModel):
    cdp_id: UUID
    tercero: str
    valor: Decimal
    fecha: date
    objeto: str


class RPOut(BaseModel):
    id: UUID
    numero: str
    cdp_id: UUID
    tercero: str
    valor: Decimal
    estado: str


class EjecucionOut(BaseModel):
    apropiacion_vigente: Decimal
    comprometido: Decimal
    obligado: Decimal
    pagado: Decimal
    disponible: Decimal
    pct_ejecucion: Decimal


# ---------------------------------------------------------------------------
# Dependencies
# ---------------------------------------------------------------------------

async def _get_session() -> AsyncSession:  # pragma: no cover — overridden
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


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

def create_router() -> APIRouter:
    router = APIRouter(prefix="/presupuestal", tags=["presupuestal"])

    @router.get("/rubros", response_model=list[RubroOut])
    async def listar_rubros(
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> list[RubroOut]:
        return [
            RubroOut(
                codigo=r.codigo,
                nombre=r.nombre,
                apropiacion_vigente=r.apropiacion_vigente,
                comprometido=r.comprometido,
                obligado=r.obligado,
                pagado=r.pagado,
                disponible=r.disponible,
            )
            for r in _presupuestal_svc._rubros.values()
        ]

    @router.post("/rubros", response_model=RubroOut, status_code=status.HTTP_201_CREATED)
    async def registrar_rubro(
        body: RubroIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> RubroOut:
        rubro = RubroPresupuestal(
            codigo=body.codigo,
            nombre=body.nombre,
            apropiacion_inicial=body.apropiacion_inicial,
        )
        _presupuestal_svc.registrar_rubro(rubro)
        return RubroOut(
            codigo=rubro.codigo,
            nombre=rubro.nombre,
            apropiacion_vigente=rubro.apropiacion_vigente,
            comprometido=rubro.comprometido,
            obligado=rubro.obligado,
            pagado=rubro.pagado,
            disponible=rubro.disponible,
        )

    @router.post("/cdp", response_model=CDPOut, status_code=status.HTTP_201_CREATED)
    async def expedir_cdp(
        body: CDPIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> CDPOut:
        sol = SolicitudCDPNomina(
            tenant_id=tenant_id,
            vigencia=body.vigencia,
            rubro_codigo=body.rubro_codigo,
            valor_estimado=body.valor_estimado,
            periodo_nomina=body.periodo_nomina,
            fecha=body.fecha,
        )
        try:
            cdp = _presupuestal_svc.expedir_cdp(sol, objeto=f"Nómina período {body.periodo_nomina}")
        except SaldoInsuficienteError as exc:
            raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
        except PresupuestalError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))
        return CDPOut(
            id=cdp.id,
            numero=cdp.numero,
            rubro_codigo=cdp.rubro_codigo,
            valor=cdp.valor,
            estado=cdp.estado.value,
        )

    @router.post("/rp", response_model=RPOut, status_code=status.HTTP_201_CREATED)
    async def expedir_rp(
        body: RPIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> RPOut:
        try:
            rp = _presupuestal_svc.expedir_rp(
                cdp_id=body.cdp_id,
                tercero=body.tercero,
                valor=body.valor,
                fecha=body.fecha,
                objeto=body.objeto,
            )
        except SaldoInsuficienteError as exc:
            raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
        except PresupuestalError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))
        return RPOut(
            id=rp.id,
            numero=rp.numero,
            cdp_id=rp.cdp_id,
            tercero=rp.tercero,
            valor=rp.valor,
            estado=rp.estado.value,
        )

    @router.get("/ejecucion/{rubro_codigo}", response_model=EjecucionOut)
    async def ejecucion(
        rubro_codigo: str,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> EjecucionOut:
        try:
            ej = _presupuestal_svc.ejecucion_rubro(rubro_codigo)
        except PresupuestalError as exc:
            raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
        return EjecucionOut(
            apropiacion_vigente=ej.apropiacion_vigente,
            comprometido=ej.comprometido,
            obligado=ej.obligado,
            pagado=ej.pagado,
            disponible=ej.disponible,
            pct_ejecucion=ej.pct_ejecucion,
        )

    return router


get_session_dependency = _get_session
get_tenant_dependency = _get_tenant_id
