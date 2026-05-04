"""M28 — Router /certificado-220."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.certificado_service import (
    AportesAnuales,
    Certificado220Service,
    LineaPagoAnual,
)
from ..domain.certificado import (
    Certificado220Error,
    Empleador220,
    Trabajador220,
)


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class GenerarIn(BaseModel):
    anio_gravable: int
    trabajador_documento: str
    trabajador_nombre: str


class CertificadoOut(BaseModel):
    id: UUID
    anio_gravable: int
    trabajador_documento: str
    trabajador_nombre: str
    total_ingresos_brutos: Decimal
    total_aportes_y_exentos: Decimal
    valor_retencion_practicada: Decimal
    texto: str


# ---------------------------------------------------------------------------
# In-memory store
# ---------------------------------------------------------------------------

_certificados: dict[tuple[int, str], object] = {}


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
    router = APIRouter(prefix="/certificado-220", tags=["certificado-220"])

    @router.post("/generar", response_model=CertificadoOut, status_code=status.HTTP_201_CREATED)
    async def generar(
        body: GenerarIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> CertificadoOut:
        """Consolida pagos del anio gravable desde liquidaciones y genera F220."""
        from sqlalchemy import select, extract
        from ...m02_motor.infrastructure.orm_models import LiquidacionEmpleadoModel
        from ...m01_maestros.infrastructure.orm_models import (
            VinculacionModel, EmpleadoPersonaModel,
        )

        # Find vinculaciones for this worker
        stmt_vinc = (
            select(VinculacionModel.id)
            .join(EmpleadoPersonaModel, VinculacionModel.persona_id == EmpleadoPersonaModel.id)
            .where(
                VinculacionModel.tenant_id == tenant_id,
                EmpleadoPersonaModel.cedula == body.trabajador_documento,
            )
        )
        vinc_ids = [row[0] for row in (await session.execute(stmt_vinc)).all()]
        if not vinc_ids:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "trabajador no encontrado")

        # Fetch all liquidaciones for year
        stmt_liq = (
            select(LiquidacionEmpleadoModel)
            .where(
                LiquidacionEmpleadoModel.tenant_id == tenant_id,
                LiquidacionEmpleadoModel.vinculacion_id.in_(vinc_ids),
                extract("year", LiquidacionEmpleadoModel.ejecutado_at) == body.anio_gravable,
            )
        )
        liqs = (await session.execute(stmt_liq)).scalars().all()

        # Build pagos and aportes from conceptos_calculados
        pagos: list[LineaPagoAnual] = []
        salud_total = Decimal("0")
        pension_total = Decimal("0")
        retencion_total = Decimal("0")

        for liq in liqs:
            for entry in (liq.conceptos_calculados or []):
                code = entry.get("code", "")
                valor = Decimal(str(entry.get("valor", 0)))
                rol = entry.get("rol", "")

                if code == "SUELDO":
                    pagos.append(LineaPagoAnual(concepto="salario", monto=abs(valor)))
                elif code in ("PRIMA", "CESANTIAS", "INTERESES_CESANTIAS"):
                    pagos.append(LineaPagoAnual(concepto="prestacion", monto=abs(valor)))
                elif code == "VACACIONES":
                    pagos.append(LineaPagoAnual(concepto="salario", monto=abs(valor)))
                elif code == "RETEFUENTE":
                    retencion_total += abs(valor)
                elif code == "APORTE_SALUD_EMP" or (rol == "aporte_emp" and "salud" in code.lower()):
                    salud_total += abs(valor)
                elif code == "APORTE_PENSION_EMP" or (rol == "aporte_emp" and "pension" in code.lower()):
                    pension_total += abs(valor)

        empleador = Empleador220(
            nit="000000000",
            dv="0",
            razon_social="Entidad",
            direccion="",
            ciudad_codigo="11001",
        )
        trabajador = Trabajador220(
            documento=body.trabajador_documento,
            tipo_documento="CC",
            nombre=body.trabajador_nombre,
            direccion="",
            ciudad_codigo="11001",
        )
        aportes = AportesAnuales(
            salud_obligatoria=salud_total,
            pension_obligatoria=pension_total,
        )

        svc = Certificado220Service()
        try:
            cert = svc.consolidar(
                tenant_id=tenant_id,
                anio_gravable=body.anio_gravable,
                empleador=empleador,
                trabajador=trabajador,
                pagos=pagos,
                aportes=aportes,
                retencion_practicada=retencion_total,
                fecha_expedicion=date.today(),
            )
        except Certificado220Error as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))

        _certificados[(body.anio_gravable, body.trabajador_documento)] = cert
        texto = svc.serializar_texto(cert)

        return CertificadoOut(
            id=cert.id,
            anio_gravable=cert.anio_gravable,
            trabajador_documento=body.trabajador_documento,
            trabajador_nombre=body.trabajador_nombre,
            total_ingresos_brutos=cert.total_ingresos_brutos(),
            total_aportes_y_exentos=cert.total_aportes_y_exentos(),
            valor_retencion_practicada=cert.valor_retencion_practicada,
            texto=texto,
        )

    @router.get("/{anio}/{documento}", response_model=CertificadoOut)
    async def obtener(
        anio: int,
        documento: str,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> CertificadoOut:
        cert = _certificados.get((anio, documento))
        if cert is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "certificado no encontrado")
        svc = Certificado220Service()
        texto = svc.serializar_texto(cert)
        return CertificadoOut(
            id=cert.id,
            anio_gravable=cert.anio_gravable,
            trabajador_documento=cert.trabajador.documento,
            trabajador_nombre=cert.trabajador.nombre,
            total_ingresos_brutos=cert.total_ingresos_brutos(),
            total_aportes_y_exentos=cert.total_aportes_y_exentos(),
            valor_retencion_practicada=cert.valor_retencion_practicada,
            texto=texto,
        )

    return router


get_session_dependency = _get_session
get_tenant_dependency = _get_tenant_id
