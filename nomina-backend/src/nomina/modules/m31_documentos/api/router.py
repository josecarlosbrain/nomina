"""M31 — Router /documentos: generación de documentos PDF de nómina."""
from __future__ import annotations

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import StreamingResponse

import io

from ..application.pdf_service import PdfService
from ..domain.documento import DatosEmpresa, DatosEmpleado


# ---------------------------------------------------------------------------
# Pydantic schemas
# ---------------------------------------------------------------------------

class EmpresaIn(BaseModel):
    nit: str
    razon_social: str
    direccion: str = "Barranquilla, Colombia"
    ciudad: str = "Barranquilla"
    telefono: str = ""
    representante_legal: str
    cargo_representante: str = "Director de Gestión Humana"


class DocumentoRequest(BaseModel):
    vinculacion_id: UUID
    empresa: EmpresaIn


class CartaRetiroRequest(DocumentoRequest):
    motivo: str = ""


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

async def _load_empleado_data(
    session: AsyncSession,
    tenant_id: UUID,
    vinculacion_id: UUID,
) -> tuple:
    """Load vinculacion + persona + cargo from DB. Returns (vinculacion, persona, cargo) rows."""
    from ...m01_maestros.infrastructure.orm_models import (
        VinculacionModel, EmpleadoPersonaModel, CargoModel,
    )

    stmt = (
        select(VinculacionModel, EmpleadoPersonaModel, CargoModel)
        .join(EmpleadoPersonaModel, VinculacionModel.persona_id == EmpleadoPersonaModel.id)
        .join(CargoModel, VinculacionModel.cargo_id == CargoModel.id)
        .where(
            VinculacionModel.tenant_id == tenant_id,
            VinculacionModel.id == vinculacion_id,
        )
    )
    result = (await session.execute(stmt)).first()
    if result is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            f"Vinculación {vinculacion_id} no encontrada",
        )
    return result


def _build_datos_empleado(vinculacion, persona, cargo) -> DatosEmpleado:
    """Build DatosEmpleado from ORM rows."""
    return DatosEmpleado(
        documento=persona.cedula,
        tipo_documento=persona.tipo_documento,
        nombres=persona.nombres,
        apellidos=persona.apellidos,
        cargo=cargo.denominacion,
        dependencia=vinculacion.centro_costo or "",
        fecha_ingreso=vinculacion.fecha_ingreso,
        fecha_retiro=vinculacion.fecha_retiro,
        salario_base=float(vinculacion.salario_base or cargo.asignacion_basica),
        tipo_contrato=vinculacion.tipo_contrato,
    )


def _build_datos_empresa(empresa_in: EmpresaIn) -> DatosEmpresa:
    """Build DatosEmpresa from Pydantic input."""
    return DatosEmpresa(
        nit=empresa_in.nit,
        razon_social=empresa_in.razon_social,
        direccion=empresa_in.direccion,
        ciudad=empresa_in.ciudad,
        telefono=empresa_in.telefono,
        representante_legal=empresa_in.representante_legal,
        cargo_representante=empresa_in.cargo_representante,
    )


def _pdf_response(pdf_bytes: bytes, filename: str) -> StreamingResponse:
    """Wrap PDF bytes in a StreamingResponse with proper headers."""
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

def create_router() -> APIRouter:
    router = APIRouter(prefix="/documentos", tags=["documentos"])
    pdf_svc = PdfService()

    @router.post("/certificado-laboral")
    async def certificado_laboral(
        body: DocumentoRequest,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> StreamingResponse:
        """Genera certificado laboral en PDF para la vinculación indicada."""
        vinculacion, persona, cargo = await _load_empleado_data(
            session, tenant_id, body.vinculacion_id,
        )
        empleado = _build_datos_empleado(vinculacion, persona, cargo)
        empresa = _build_datos_empresa(body.empresa)

        pdf_bytes = pdf_svc.generar_certificado_laboral(
            empresa=empresa,
            empleado=empleado,
            fecha_expedicion=date.today(),
        )
        return _pdf_response(
            pdf_bytes,
            f"certificado_laboral_{persona.cedula}.pdf",
        )

    @router.post("/carta-ingreso")
    async def carta_ingreso(
        body: DocumentoRequest,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> StreamingResponse:
        """Genera carta de ingreso/vinculación en PDF."""
        vinculacion, persona, cargo = await _load_empleado_data(
            session, tenant_id, body.vinculacion_id,
        )
        empleado = _build_datos_empleado(vinculacion, persona, cargo)
        empresa = _build_datos_empresa(body.empresa)

        pdf_bytes = pdf_svc.generar_carta_ingreso(
            empresa=empresa,
            empleado=empleado,
            fecha_expedicion=date.today(),
        )
        return _pdf_response(
            pdf_bytes,
            f"carta_ingreso_{persona.cedula}.pdf",
        )

    @router.post("/carta-retiro")
    async def carta_retiro(
        body: CartaRetiroRequest,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> StreamingResponse:
        """Genera carta de retiro/terminación en PDF."""
        vinculacion, persona, cargo = await _load_empleado_data(
            session, tenant_id, body.vinculacion_id,
        )
        if vinculacion.fecha_retiro is None:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_ENTITY,
                "La vinculación no tiene fecha de retiro registrada",
            )
        empleado = _build_datos_empleado(vinculacion, persona, cargo)
        empresa = _build_datos_empresa(body.empresa)

        pdf_bytes = pdf_svc.generar_carta_retiro(
            empresa=empresa,
            empleado=empleado,
            fecha_expedicion=date.today(),
            motivo=body.motivo,
        )
        return _pdf_response(
            pdf_bytes,
            f"carta_retiro_{persona.cedula}.pdf",
        )

    @router.post("/comprobante-liquidacion")
    async def comprobante_liquidacion(
        body: DocumentoRequest,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> StreamingResponse:
        """Genera comprobante de liquidación definitiva en PDF."""
        from ...m12_liquidacion_definitiva.infrastructure.orm_models import (
            LiquidacionDefinitivaModel,
        )

        vinculacion, persona, cargo = await _load_empleado_data(
            session, tenant_id, body.vinculacion_id,
        )
        empleado = _build_datos_empleado(vinculacion, persona, cargo)
        empresa = _build_datos_empresa(body.empresa)

        # Find the most recent liquidacion definitiva for this vinculacion
        stmt = (
            select(LiquidacionDefinitivaModel)
            .where(
                LiquidacionDefinitivaModel.tenant_id == tenant_id,
                LiquidacionDefinitivaModel.vinculacion_id == body.vinculacion_id,
            )
            .order_by(LiquidacionDefinitivaModel.created_at.desc())
            .limit(1)
        )
        liq_row = (await session.execute(stmt)).scalar_one_or_none()
        if liq_row is None:
            raise HTTPException(
                status.HTTP_404_NOT_FOUND,
                f"No se encontró liquidación definitiva para vinculación {body.vinculacion_id}",
            )

        liquidacion = {
            "cesantias": float(liq_row.cesantias),
            "intereses_cesantias": float(liq_row.intereses_cesantias),
            "prima_servicios": float(liq_row.prima_servicios),
            "vacaciones": float(liq_row.vacaciones),
            "indemnizacion_moratoria": float(liq_row.indemnizacion_moratoria),
            "total": float(liq_row.total),
            "dias_trabajados": liq_row.dias_trabajados,
        }

        pdf_bytes = pdf_svc.generar_comprobante_liquidacion(
            empresa=empresa,
            empleado=empleado,
            fecha_expedicion=date.today(),
            liquidacion=liquidacion,
        )
        return _pdf_response(
            pdf_bytes,
            f"comprobante_liquidacion_{persona.cedula}.pdf",
        )

    return router


get_session_dependency = _get_session
get_tenant_dependency = _get_tenant_id
