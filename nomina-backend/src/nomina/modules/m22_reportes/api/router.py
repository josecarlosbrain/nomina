"""M22 — Router /reportes."""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import Response

from ..application.reportes_service import ReportesService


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

def _csv_response(csv_text: str, filename: str) -> Response:
    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


async def _latest_liquidaciones(session: AsyncSession, tenant_id: UUID, periodo_id: UUID):
    """Return latest-snapshot liquidaciones joined with persona + cargo."""
    from sqlalchemy import select
    from ...m02_motor.infrastructure.orm_models import LiquidacionEmpleadoModel
    from ...m01_maestros.infrastructure.orm_models import (
        VinculacionModel, EmpleadoPersonaModel, CargoModel,
    )

    latest = (
        select(
            LiquidacionEmpleadoModel.vinculacion_id,
            LiquidacionEmpleadoModel.snapshot_version,
        )
        .where(
            LiquidacionEmpleadoModel.tenant_id == tenant_id,
            LiquidacionEmpleadoModel.periodo_id == periodo_id,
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
            CargoModel.denominacion,
        )
        .join(latest, (
            (LiquidacionEmpleadoModel.vinculacion_id == latest.c.vinculacion_id)
            & (LiquidacionEmpleadoModel.snapshot_version == latest.c.snapshot_version)
        ))
        .join(VinculacionModel, LiquidacionEmpleadoModel.vinculacion_id == VinculacionModel.id)
        .join(EmpleadoPersonaModel, VinculacionModel.persona_id == EmpleadoPersonaModel.id)
        .join(CargoModel, VinculacionModel.cargo_id == CargoModel.id)
        .where(
            LiquidacionEmpleadoModel.tenant_id == tenant_id,
            LiquidacionEmpleadoModel.periodo_id == periodo_id,
        )
        .order_by(EmpleadoPersonaModel.apellidos)
    )
    return (await session.execute(stmt)).all()


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

def create_router() -> APIRouter:
    router = APIRouter(prefix="/reportes", tags=["reportes"])

    @router.get("/nomina-mensual")
    async def nomina_mensual(
        periodo_id: UUID = Query(...),
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> Response:
        rows = await _latest_liquidaciones(session, tenant_id, periodo_id)
        if not rows:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "sin liquidaciones para el período")
        liquidaciones = [
            {
                "empleado_documento": cedula,
                "empleado_nombre": f"{apellidos} {nombres}",
                "cargo": cargo,
                "total_devengado": float(le.total_devengos),
                "total_deducido": float(le.total_deducciones),
                "neto": float(le.neto),
            }
            for le, cedula, nombres, apellidos, cargo in rows
        ]
        svc = ReportesService()
        csv_text = svc.reporte_nomina_mensual(str(periodo_id), liquidaciones)
        return _csv_response(csv_text, f"nomina_mensual_{periodo_id}.csv")

    @router.get("/parafiscales")
    async def parafiscales(
        periodo_id: UUID = Query(...),
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> Response:
        rows = await _latest_liquidaciones(session, tenant_id, periodo_id)
        if not rows:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "sin liquidaciones para el período")
        aportes = []
        for le, cedula, nombres, apellidos, cargo in rows:
            for entry in (le.conceptos_calculados or []):
                rol = entry.get("rol", "")
                if rol in ("aporte_emp", "aporte_empr"):
                    aportes.append({
                        "operador": entry.get("code", ""),
                        "tipo": rol,
                        "ibc": float(entry.get("ibc", 0)),
                        "porcentaje": float(entry.get("porcentaje", 0)),
                        "valor": float(entry.get("valor", 0)),
                    })
        svc = ReportesService()
        csv_text = svc.reporte_parafiscales(aportes)
        return _csv_response(csv_text, f"parafiscales_{periodo_id}.csv")

    @router.get("/terceros")
    async def terceros(
        periodo_id: UUID = Query(...),
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> Response:
        rows = await _latest_liquidaciones(session, tenant_id, periodo_id)
        if not rows:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "sin liquidaciones para el período")
        pagos: list[dict] = []
        TERCERO_CODES = {"LIBRANZA", "EMBARGO", "SINDICATO", "COOPERATIVA"}
        for le, cedula, nombres, apellidos, cargo in rows:
            for entry in (le.conceptos_calculados or []):
                code = entry.get("code", "")
                if code in TERCERO_CODES:
                    pagos.append({
                        "nit_tercero": code,
                        "nombre": code,
                        "concepto": code,
                        "valor": float(entry.get("valor", 0)),
                        "periodo": str(periodo_id),
                    })
        svc = ReportesService()
        csv_text = svc.reporte_pagos_terceros(pagos)
        return _csv_response(csv_text, f"terceros_{periodo_id}.csv")

    @router.get("/retenciones")
    async def retenciones(
        periodo_id: UUID = Query(...),
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> Response:
        rows = await _latest_liquidaciones(session, tenant_id, periodo_id)
        if not rows:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "sin liquidaciones para el período")
        rets: list[dict] = []
        for le, cedula, nombres, apellidos, cargo in rows:
            conceptos = {e.get("code", ""): float(e.get("valor", 0)) for e in (le.conceptos_calculados or [])}
            retefuente = conceptos.get("RETEFUENTE", 0)
            if retefuente != 0:
                rets.append({
                    "empleado_documento": cedula,
                    "empleado_nombre": f"{apellidos} {nombres}",
                    "base_gravable": float(le.total_devengos),
                    "uvt_base": 0,
                    "retencion_mes": abs(retefuente),
                    "retencion_acumulada": abs(retefuente),
                })
        svc = ReportesService()
        csv_text = svc.reporte_retenciones(rets)
        return _csv_response(csv_text, f"retenciones_{periodo_id}.csv")

    @router.get("/presupuestal")
    async def presupuestal(
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> Response:
        # Presupuestal is in-memory in m27; delegate to its singleton
        from ...m27_presupuestal.api.router import _presupuestal_svc
        rubros_data: list[dict] = []
        for codigo, rubro in _presupuestal_svc._rubros.items():
            pct = (
                (rubro.comprometido / rubro.apropiacion_vigente * 100)
                if rubro.apropiacion_vigente > 0
                else 0
            )
            rubros_data.append({
                "codigo": rubro.codigo,
                "nombre": rubro.nombre,
                "apropiacion_vigente": float(rubro.apropiacion_vigente),
                "comprometido": float(rubro.comprometido),
                "obligado": float(rubro.obligado),
                "pagado": float(rubro.pagado),
                "disponible": float(rubro.disponible),
                "pct_ejecucion": float(pct),
            })
        svc = ReportesService()
        csv_text = svc.reporte_presupuestal(rubros_data)
        return _csv_response(csv_text, "presupuestal.csv")

    return router


get_session_dependency = _get_session
get_tenant_dependency = _get_tenant_id
