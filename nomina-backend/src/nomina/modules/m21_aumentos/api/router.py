"""M21 — Router /aumentos."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.retroactivo_service import RetroactivoService


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class PeriodoRetroOut(BaseModel):
    anio: int
    mes: int
    dias_laborados: int
    salario_anterior: Decimal
    salario_nuevo: Decimal
    diferencia: Decimal


class RetroactivoOut(BaseModel):
    vinculacion_id: str
    fecha_vigencia: date
    fecha_decreto: date
    periodos: list[PeriodoRetroOut]
    total_retroactivo: Decimal
    impacto_cesantias: Decimal
    planillas_n: list[dict]


class CalcularIn(BaseModel):
    vinculacion_id: UUID
    salario_anterior: Decimal
    salario_nuevo: Decimal
    fecha_vigencia: date
    fecha_decreto: date
    fecha_hasta: date


class AplicarIn(BaseModel):
    vinculacion_id: UUID
    salario_anterior: Decimal
    salario_nuevo: Decimal
    fecha_vigencia: date
    fecha_decreto: date
    fecha_hasta: date


class AplicarMasivoIn(BaseModel):
    tipo_nomina_id: UUID
    porcentaje: Decimal  # ej: 5.5 para 5.5%
    fecha_vigencia: date
    fecha_decreto: date
    fecha_hasta: date
    periodo_pago_retroactivo_id: UUID  # periodo donde se paga el retroactivo


class AumentoMasivoResultOut(BaseModel):
    total_empleados: int
    porcentaje: Decimal
    tipo_nomina_id: str
    periodo_pago_retroactivo_id: str
    detalle: list[dict]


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

def _to_out(result) -> RetroactivoOut:
    return RetroactivoOut(
        vinculacion_id=str(result.vinculacion_id),
        fecha_vigencia=result.fecha_vigencia,
        fecha_decreto=result.fecha_decreto,
        periodos=[
            PeriodoRetroOut(
                anio=p.anio,
                mes=p.mes,
                dias_laborados=p.dias_laborados,
                salario_anterior=p.salario_anterior,
                salario_nuevo=p.salario_nuevo,
                diferencia=p.diferencia,
            )
            for p in result.periodos
        ],
        total_retroactivo=result.total_retroactivo,
        impacto_cesantias=result.impacto_cesantias,
        planillas_n=result.planillas_n,
    )


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

def create_router() -> APIRouter:
    router = APIRouter(prefix="/aumentos", tags=["aumentos"])

    @router.post("/calcular-retroactivo", response_model=RetroactivoOut)
    async def calcular_retroactivo(
        body: CalcularIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> RetroactivoOut:
        svc = RetroactivoService()
        try:
            result = svc.calcular(
                vinculacion_id=body.vinculacion_id,
                salario_anterior=body.salario_anterior,
                salario_nuevo=body.salario_nuevo,
                fecha_vigencia=body.fecha_vigencia,
                fecha_decreto=body.fecha_decreto,
                fecha_hasta=body.fecha_hasta,
            )
        except ValueError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))
        return _to_out(result)

    @router.post("/aplicar", response_model=RetroactivoOut)
    async def aplicar(
        body: AplicarIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> RetroactivoOut:
        svc = RetroactivoService()
        try:
            result = svc.calcular(
                vinculacion_id=body.vinculacion_id,
                salario_anterior=body.salario_anterior,
                salario_nuevo=body.salario_nuevo,
                fecha_vigencia=body.fecha_vigencia,
                fecha_decreto=body.fecha_decreto,
                fecha_hasta=body.fecha_hasta,
            )
        except ValueError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))

        # Apply salary change to vinculacion via ORM update
        from sqlalchemy import update
        from ...m01_maestros.infrastructure.orm_models import VinculacionModel

        await session.execute(
            update(VinculacionModel)
            .where(
                VinculacionModel.id == body.vinculacion_id,
                VinculacionModel.tenant_id == tenant_id,
            )
            .values(salario_base=body.salario_nuevo)
        )
        await session.commit()

        return _to_out(result)

    @router.post("/aplicar-masivo", response_model=AumentoMasivoResultOut)
    async def aplicar_masivo(
        body: AplicarMasivoIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> AumentoMasivoResultOut:
        """Aplica aumento por porcentaje a todos los empleados activos de un tipo de nomina.
        Crea retroactivos pendientes vinculados al periodo de pago."""
        from sqlalchemy import select
        from ...m01_maestros.infrastructure.orm_models import VinculacionModel, EmpleadoPersonaModel
        from ..infrastructure.orm import RetroactivoRepository

        if body.porcentaje <= 0:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "porcentaje debe ser positivo")

        # Obtener vinculaciones activas del tipo de nomina
        stmt = (
            select(VinculacionModel, EmpleadoPersonaModel)
            .join(EmpleadoPersonaModel, VinculacionModel.persona_id == EmpleadoPersonaModel.id)
            .where(
                VinculacionModel.tenant_id == tenant_id,
                VinculacionModel.estado.in_(["ACTIVO", "ACTIVA"]),
                VinculacionModel.tipo_nomina_id == body.tipo_nomina_id,
            )
        )
        rows = (await session.execute(stmt)).all()
        if not rows:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "No se encontraron vinculaciones activas para este tipo de nomina")

        factor = Decimal("1") + body.porcentaje / Decimal("100")
        svc = RetroactivoService()
        retro_repo = RetroactivoRepository(session, tenant_id)
        detalle = []

        for vinc, persona in rows:
            salario_anterior = vinc.salario_base or Decimal("0")
            salario_nuevo = (salario_anterior * factor).quantize(Decimal("1"))

            # Calcular retroactivo
            try:
                result = svc.calcular(
                    vinculacion_id=vinc.id,
                    salario_anterior=salario_anterior,
                    salario_nuevo=salario_nuevo,
                    fecha_vigencia=body.fecha_vigencia,
                    fecha_decreto=body.fecha_decreto,
                    fecha_hasta=body.fecha_hasta,
                )
                retroactivo = result.total_retroactivo
            except ValueError:
                retroactivo = Decimal("0")

            # Actualizar salario
            vinc.salario_base = salario_nuevo
            await session.flush()

            # Crear retroactivo pendiente si hay monto
            if retroactivo > 0:
                await retro_repo.add(
                    vinculacion_id=vinc.id,
                    tipo_nomina_id=body.tipo_nomina_id,
                    periodo_pago_id=body.periodo_pago_retroactivo_id,
                    salario_anterior=salario_anterior,
                    salario_nuevo=salario_nuevo,
                    fecha_vigencia=body.fecha_vigencia,
                    fecha_decreto=body.fecha_decreto,
                    fecha_hasta=body.fecha_hasta,
                    monto_retroactivo=retroactivo,
                )

            detalle.append({
                "vinculacion_id": str(vinc.id),
                "cedula": persona.cedula,
                "nombre": f"{persona.nombres} {persona.apellidos}",
                "salario_anterior": str(salario_anterior),
                "salario_nuevo": str(salario_nuevo),
                "diferencia": str(salario_nuevo - salario_anterior),
                "retroactivo": str(retroactivo),
            })

        await session.commit()
        return AumentoMasivoResultOut(
            total_empleados=len(detalle),
            porcentaje=body.porcentaje,
            tipo_nomina_id=str(body.tipo_nomina_id),
            periodo_pago_retroactivo_id=str(body.periodo_pago_retroactivo_id),
            detalle=detalle,
        )

    return router


get_session_dependency = _get_session
get_tenant_dependency = _get_tenant_id
