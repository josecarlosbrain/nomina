"""M07 — Router /sustitucion."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.sustitucion_service import SustitucionService
from ..domain.beneficiario import Beneficiario, TipoBeneficiario
from ..domain.exceptions import SustitucionSinBeneficiariosError
from ..infrastructure.sustitucion_repository import SustitucionRepository


class BeneficiarioIn(BaseModel):
    pensionado_id: UUID
    nombre: str
    tipo: TipoBeneficiario
    fecha_nacimiento: date
    convivencia_anios: int = 0
    tiempo_convivencia_dias: int = 0
    estudiando: bool = False
    invalidez: bool = False


class BeneficiarioOut(BaseModel):
    id: UUID
    nombre: str
    tipo: TipoBeneficiario
    fecha_nacimiento: date
    convivencia_anios: int
    tiempo_convivencia_dias: int
    estudiando: bool
    invalidez: bool


class CalcularRepartoIn(BaseModel):
    pensionado_id: UUID
    periodo_id: UUID
    mesada: Decimal
    causante_pensionado: bool = True
    persistir: bool = True


class AsignacionOut(BaseModel):
    beneficiario_id: UUID
    monto: Decimal
    proporcion: Decimal


class RepartoOut(BaseModel):
    mesada: Decimal
    asignaciones: list[AsignacionOut]


async def _get_session() -> AsyncSession:  # pragma: no cover
    raise NotImplementedError


async def _get_tenant_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    # Prefer TenantContext (set by JWTAuthMiddleware); fallback al header.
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


def create_router() -> APIRouter:
    router = APIRouter(prefix="/sustitucion", tags=["sustitucion"])

    @router.post(
        "/beneficiarios",
        response_model=BeneficiarioOut,
        status_code=status.HTTP_201_CREATED,
    )
    async def crear_beneficiario(
        body: BeneficiarioIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> BeneficiarioOut:
        b = Beneficiario(
            id=uuid4(),
            nombre=body.nombre,
            tipo=body.tipo,
            fecha_nacimiento=body.fecha_nacimiento,
            convivencia_anios=body.convivencia_anios,
            tiempo_convivencia_dias=body.tiempo_convivencia_dias,
            estudiando=body.estudiando,
            invalidez=body.invalidez,
        )
        repo = SustitucionRepository(session, tenant_id)
        await repo.add_beneficiario(body.pensionado_id, b)
        await session.commit()
        return BeneficiarioOut(**b.__dict__)

    @router.post("/calcular-reparto", response_model=RepartoOut)
    async def calcular_reparto(
        body: CalcularRepartoIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> RepartoOut:
        repo = SustitucionRepository(session, tenant_id)
        beneficiarios = await repo.list_beneficiarios(body.pensionado_id)
        if not beneficiarios:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_ENTITY,
                "no hay beneficiarios registrados para el pensionado",
            )
        try:
            reparto = SustitucionService().calcular_reparto(
                body.mesada, beneficiarios, body.causante_pensionado
            )
        except SustitucionSinBeneficiariosError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))

        if body.persistir:
            for a in reparto.asignaciones:
                await repo.add_asignacion(
                    pensionado_id=body.pensionado_id,
                    beneficiario_id=a.beneficiario.id,
                    periodo_id=body.periodo_id,
                    mesada_base=reparto.mesada,
                    proporcion=a.proporcion,
                    monto=a.monto,
                )
            await session.commit()

        return RepartoOut(
            mesada=reparto.mesada,
            asignaciones=[
                AsignacionOut(
                    beneficiario_id=a.beneficiario.id,
                    monto=a.monto,
                    proporcion=a.proporcion,
                )
                for a in reparto.asignaciones
            ],
        )

    return router


get_session_dependency = _get_session
get_tenant_dependency = _get_tenant_id
