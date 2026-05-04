"""M20 — Router /mesada."""
from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.mesada_service import MesadaService
from ..domain.mesada import (
    Beneficiario,
    MesadaInvalidaError,
    TipoBeneficiario,
)


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class CompartidaIn(BaseModel):
    periodo: str
    titular_doc: str
    titular_nombre: str
    valor_total: Decimal
    pct_empleador: Decimal


class BeneficiarioIn(BaseModel):
    documento: str
    nombre: str
    tipo: TipoBeneficiario
    vigente: bool = True


class SustitucionIn(BaseModel):
    periodo: str
    valor_total: Decimal
    beneficiarios: list[BeneficiarioIn]


class CuotaOut(BaseModel):
    beneficiario_documento: str
    beneficiario_nombre: str
    valor: Decimal
    parte: str


class PagoMesadaOut(BaseModel):
    id: UUID
    periodo: str
    tipo: str
    valor_total: Decimal
    cuotas: list[CuotaOut]
    suma_cuotas: Decimal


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
# Helpers
# ---------------------------------------------------------------------------

def _to_out(pago) -> PagoMesadaOut:
    return PagoMesadaOut(
        id=pago.id,
        periodo=pago.periodo,
        tipo=pago.tipo.value,
        valor_total=pago.valor_total,
        cuotas=[
            CuotaOut(
                beneficiario_documento=c.beneficiario_documento,
                beneficiario_nombre=c.beneficiario_nombre,
                valor=c.valor,
                parte=c.parte,
            )
            for c in pago.cuotas
        ],
        suma_cuotas=pago.suma_cuotas(),
    )


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

def create_router() -> APIRouter:
    router = APIRouter(prefix="/mesada", tags=["mesada-dividida"])

    @router.post("/compartida", response_model=PagoMesadaOut, status_code=status.HTTP_201_CREATED)
    async def compartida(
        body: CompartidaIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> PagoMesadaOut:
        svc = MesadaService()
        try:
            pago = svc.dividir_compartida(
                tenant_id=tenant_id,
                periodo=body.periodo,
                titular_doc=body.titular_doc,
                titular_nombre=body.titular_nombre,
                valor_total=body.valor_total,
                pct_empleador=body.pct_empleador,
            )
        except MesadaInvalidaError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))
        return _to_out(pago)

    @router.post("/sustitucion", response_model=PagoMesadaOut, status_code=status.HTTP_201_CREATED)
    async def sustitucion(
        body: SustitucionIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> PagoMesadaOut:
        beneficiarios = [
            Beneficiario(
                documento=b.documento,
                nombre=b.nombre,
                tipo=b.tipo,
                porcentaje=Decimal("0"),  # not used by dividir_sustitucion
                vigente=b.vigente,
            )
            for b in body.beneficiarios
        ]
        svc = MesadaService()
        try:
            pago = svc.dividir_sustitucion(
                tenant_id=tenant_id,
                periodo=body.periodo,
                valor_total=body.valor_total,
                beneficiarios=beneficiarios,
            )
        except MesadaInvalidaError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))
        return _to_out(pago)

    return router


get_session_dependency = _get_session
get_tenant_dependency = _get_tenant_id
