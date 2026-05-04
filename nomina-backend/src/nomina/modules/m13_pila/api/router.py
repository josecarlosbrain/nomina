"""M13 — Router /pila."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.aportes_service import AportesService
from ..application.pila_service import PilaService
from ..application.validador_pila import (
    DatosAportante,
    EmpleadoInfo,
    ValidadorPilaService,
)
from ..infrastructure.pila_repository import PilaRepository


class EmpleadoEntrada(BaseModel):
    vinculacion_id: UUID
    documento: str
    ibc: Decimal
    ab: Decimal


class GenerarPlanillaIn(BaseModel):
    periodo_id: UUID
    tipo_planilla: str = "E"
    smlmv: Decimal
    arl_tarifa: Decimal = Decimal("0.00522")
    empleados: list[EmpleadoEntrada]


class GenerarPlanillaOut(BaseModel):
    planilla_id: UUID
    tipo_planilla: str
    total_aportes: Decimal
    n_lineas: int


class ValidadorPilaIn(BaseModel):
    periodo_id: UUID
    nit_aportante: str
    razon_social: str
    dv: str
    fecha_pago: date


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
    router = APIRouter(prefix="/pila", tags=["pila"])

    @router.post(
        "/planillas",
        response_model=GenerarPlanillaOut,
        status_code=status.HTTP_201_CREATED,
    )
    async def generar_planilla(
        body: GenerarPlanillaIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> GenerarPlanillaOut:
        if body.tipo_planilla not in ("E", "N", "S", "Y", "A"):
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_ENTITY,
                "tipo_planilla debe estar en {E,N,S,Y,A}",
            )
        ap = AportesService()
        empleados_iter = []
        for e in body.empleados:
            resumen = ap.calcular_aportes(
                ibc=e.ibc, ab=e.ab, smlmv=body.smlmv, arl_tarifa=body.arl_tarifa
            )
            empleados_iter.append((str(e.vinculacion_id), e.documento, resumen))
        planilla = PilaService().generar_planilla(
            periodo_id=body.periodo_id,
            tipo_planilla=body.tipo_planilla,
            empleados=empleados_iter,
        )
        repo = PilaRepository(session, tenant_id)
        pid = await repo.add_planilla(planilla)
        await session.commit()
        return GenerarPlanillaOut(
            planilla_id=pid,
            tipo_planilla=body.tipo_planilla,
            total_aportes=planilla.total_aportes(),
            n_lineas=len(planilla.lineas),
        )

    @router.post("/validador")
    async def generar_archivo_plano(
        body: ValidadorPilaIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> PlainTextResponse:
        """Genera el archivo plano PILA (formato SOI / Mi Planilla) para el
        período solicitado.  Devuelve ``text/plain`` con Content-Disposition
        attachment para descarga directa."""

        from ..infrastructure.orm_models import LineaPilaModel, PlanillaPilaModel

        # 1. Buscar planilla del período
        result = await session.execute(
            select(PlanillaPilaModel).where(
                PlanillaPilaModel.tenant_id == tenant_id,
                PlanillaPilaModel.periodo_id == body.periodo_id,
            )
        )
        planilla_row = result.scalars().first()
        if planilla_row is None:
            raise HTTPException(
                status.HTTP_404_NOT_FOUND,
                "No existe planilla PILA para este período.",
            )

        # 2. Cargar líneas
        lines_result = await session.execute(
            select(LineaPilaModel).where(
                LineaPilaModel.tenant_id == tenant_id,
                LineaPilaModel.planilla_id == planilla_row.id,
            )
        )
        lineas_rows = lines_result.scalars().all()

        # 3. Reconstruir PlanillaPila domain object
        from ..application.pila_service import LineaPila, PlanillaPila as PP

        planilla = PP(
            periodo_id=planilla_row.periodo_id,
            tipo_planilla=planilla_row.tipo_planilla,
            lineas=[
                LineaPila(
                    vinculacion_id=str(lr.vinculacion_id),
                    documento="",
                    tipo_cotizante=lr.tipo_cotizante or "01",
                    novedad=lr.novedad,
                    ibc=lr.ibc,
                    salud_empleado=lr.salud_empleado,
                    salud_empleador=lr.salud_empleador,
                    pension_empleado=lr.pension_empleado,
                    pension_empleador=lr.pension_empleador,
                    arl=lr.arl,
                    sena=lr.sena,
                    icbf=lr.icbf,
                    ccf=lr.ccf,
                )
                for lr in lineas_rows
            ],
        )

        # 4. Cargar datos de empleados (vinculación → persona)
        #    Intentamos leer de la tabla de vinculaciones / personas.
        #    Si no existe la tabla, generamos EmpleadoInfo mínimo.
        empleados_info: list[EmpleadoInfo] = []
        try:
            from ...m01_maestros.infrastructure.orm_models import (
                PersonaModel,
                VinculacionModel,
            )

            vinc_ids = [lr.vinculacion_id for lr in lineas_rows]
            vinc_result = await session.execute(
                select(VinculacionModel, PersonaModel)
                .join(
                    PersonaModel,
                    PersonaModel.id == VinculacionModel.persona_id,
                )
                .where(
                    VinculacionModel.tenant_id == tenant_id,
                    VinculacionModel.id.in_(vinc_ids),
                )
            )
            for vinc, persona in vinc_result.all():
                empleados_info.append(
                    EmpleadoInfo(
                        vinculacion_id=str(vinc.id),
                        tipo_documento=getattr(persona, "tipo_documento", "CC"),
                        documento=getattr(persona, "documento", ""),
                        apellido1=getattr(persona, "apellido1", "") or getattr(persona, "apellidos", "").split(" ")[0] if hasattr(persona, "apellidos") else "",
                        apellido2=getattr(persona, "apellido2", "") or (" ".join(getattr(persona, "apellidos", "").split(" ")[1:]) if hasattr(persona, "apellidos") else ""),
                        nombre1=getattr(persona, "nombre1", "") or getattr(persona, "nombres", "").split(" ")[0] if hasattr(persona, "nombres") else "",
                        nombre2=getattr(persona, "nombre2", "") or (" ".join(getattr(persona, "nombres", "").split(" ")[1:]) if hasattr(persona, "nombres") else ""),
                        codigo_afp=getattr(vinc, "afp_codigo", "") or "",
                        codigo_eps=getattr(vinc, "eps_codigo", "") or "",
                        codigo_arl=getattr(vinc, "arl_codigo", "") or "",
                        codigo_ccf=getattr(vinc, "ccf_codigo", "") or "",
                    )
                )
        except Exception:
            # Fallback: EmpleadoInfo mínimos desde la línea
            for lr in lineas_rows:
                empleados_info.append(
                    EmpleadoInfo(
                        vinculacion_id=str(lr.vinculacion_id),
                        tipo_documento="CC",
                        documento="",
                        apellido1="",
                        apellido2="",
                        nombre1="",
                        nombre2="",
                    )
                )

        # 5. Generar archivo
        aportante = DatosAportante(
            razon_social=body.razon_social,
            nit=body.nit_aportante,
            dv=body.dv,
            tipo_planilla=planilla_row.tipo_planilla,
        )
        svc = ValidadorPilaService()
        contenido = svc.generar_archivo(
            aportante=aportante,
            planilla=planilla,
            empleados_info=empleados_info,
            fecha_pago=body.fecha_pago,
        )

        periodo_str = body.fecha_pago.strftime("%Y%m")
        filename = f"pila_{body.nit_aportante}_{periodo_str}.txt"

        return PlainTextResponse(
            content=contenido,
            media_type="text/plain",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    return router


get_session_dependency = _get_session
get_tenant_dependency = _get_tenant_id
