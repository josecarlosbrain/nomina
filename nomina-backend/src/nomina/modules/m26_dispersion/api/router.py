"""M26 — Router /dispersion."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import Response

from ..application.dispersion_service import DispersionService, EmpleadoPago
from ..domain.dispersion import FormatoBanco, TipoCuenta


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class GenerarIn(BaseModel):
    periodo_id: UUID
    formato: FormatoBanco
    banco_pagador: str
    fecha_pago: date
    numero_nomina: str


class GenerarOut(BaseModel):
    id: UUID
    formato: str
    total: Decimal
    n_lineas: int
    empleados_sin_cuenta: list[str]
    empleados_sin_banco: list[str]


# ---------------------------------------------------------------------------
# In-memory store
# ---------------------------------------------------------------------------

_archivos: dict[UUID, object] = {}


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
    router = APIRouter(prefix="/dispersion", tags=["dispersion"])

    @router.post("/generar", response_model=GenerarOut, status_code=status.HTTP_201_CREATED)
    async def generar(
        body: GenerarIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> GenerarOut:
        from sqlalchemy import select
        from ...m02_motor.infrastructure.orm_models import LiquidacionEmpleadoModel
        from ...m01_maestros.infrastructure.orm_models import (
            VinculacionModel, EmpleadoPersonaModel,
        )

        # Latest snapshot per vinculacion
        latest = (
            select(
                LiquidacionEmpleadoModel.vinculacion_id,
                LiquidacionEmpleadoModel.snapshot_version,
            )
            .where(
                LiquidacionEmpleadoModel.tenant_id == tenant_id,
                LiquidacionEmpleadoModel.periodo_id == body.periodo_id,
            )
            .distinct(LiquidacionEmpleadoModel.vinculacion_id)
            .order_by(
                LiquidacionEmpleadoModel.vinculacion_id,
                LiquidacionEmpleadoModel.snapshot_version.desc(),
            )
        ).subquery("latest")

        stmt = (
            select(
                LiquidacionEmpleadoModel,
                EmpleadoPersonaModel.cedula,
                EmpleadoPersonaModel.nombres,
                EmpleadoPersonaModel.apellidos,
                VinculacionModel.cuenta_bancaria,
                VinculacionModel.banco_codigo,
            )
            .join(latest, (
                (LiquidacionEmpleadoModel.vinculacion_id == latest.c.vinculacion_id)
                & (LiquidacionEmpleadoModel.snapshot_version == latest.c.snapshot_version)
            ))
            .join(VinculacionModel, LiquidacionEmpleadoModel.vinculacion_id == VinculacionModel.id)
            .join(EmpleadoPersonaModel, VinculacionModel.persona_id == EmpleadoPersonaModel.id)
            .where(
                LiquidacionEmpleadoModel.tenant_id == tenant_id,
                LiquidacionEmpleadoModel.periodo_id == body.periodo_id,
            )
        )
        rows = (await session.execute(stmt)).all()

        if not rows:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "sin liquidaciones para el período")

        empleados = [
            EmpleadoPago(
                documento=cedula,
                nombre=f"{apellidos} {nombres}",
                banco_destino=banco_codigo or "",
                tipo_cuenta=TipoCuenta.AHORROS,
                numero_cuenta=cuenta_bancaria or "",
                neto=le.neto,
            )
            for le, cedula, nombres, apellidos, cuenta_bancaria, banco_codigo in rows
        ]

        svc = DispersionService()
        archivo, reporte = svc.generar_archivo_empleados(
            tenant_id=tenant_id,
            periodo_id=body.periodo_id,
            empleados=empleados,
            formato=body.formato,
            banco_pagador=body.banco_pagador,
            fecha_pago=body.fecha_pago,
            numero_nomina=body.numero_nomina,
        )
        _archivos[archivo.id] = archivo
        return GenerarOut(
            id=archivo.id,
            formato=archivo.formato.value,
            total=archivo.total,
            n_lineas=len(archivo.lineas),
            empleados_sin_cuenta=reporte.empleados_sin_cuenta,
            empleados_sin_banco=reporte.empleados_sin_banco,
        )

    @router.get("/{archivo_id}/descargar")
    async def descargar(
        archivo_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> Response:
        archivo = _archivos.get(archivo_id)
        if archivo is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "archivo no encontrado")
        svc = DispersionService()
        if archivo.formato == FormatoBanco.PAIN001_ISO20022:
            content = svc.serializar_pain001(archivo)
        else:
            content = svc.serializar_txt_ancho_fijo(archivo)
        return Response(
            content=content,
            media_type="text/plain",
            headers={
                "Content-Disposition": f'attachment; filename="dispersion_{archivo_id}.txt"',
            },
        )

    return router


get_session_dependency = _get_session
get_tenant_dependency = _get_tenant_id
