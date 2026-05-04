"""M14 — Router /nomina-electronica: generación y consulta de documentos DIAN."""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, status
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.ubl_builder import UblBuilder
from ..domain.documento import (
    Deduccion, Devengo, DocumentoNomina, EstadoDian, TipoDocumentoDian,
)


class GenerarNEIn(BaseModel):
    periodo_id: UUID
    nit_empleador: str = "900123456"
    software_id: str = "NOMINA-IT"
    software_pin: str = "12345"


class NEOut(BaseModel):
    id: UUID
    periodo_id: UUID
    vinculacion_id: UUID
    tipo_documento: str
    estado: str
    cune: str | None
    total_devengos: float
    total_deducciones: float
    total_neto: float
    fecha_generacion: str


async def _get_session() -> AsyncSession:
    raise NotImplementedError


async def _get_tenant_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    from ....core.tenant.domain.tenant_context import TenantContext
    ctx = TenantContext.current()
    if ctx and ctx.tenant_id:
        return ctx.tenant_id
    if x_tenant_id is None:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "X-Tenant-Id requerido")
    return UUID(x_tenant_id)


def create_router() -> APIRouter:
    router = APIRouter(prefix="/nomina-electronica", tags=["nomina electronica DIAN"])

    @router.post("/generar", response_model=list[NEOut])
    async def generar_nomina_electronica(
        body: GenerarNEIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        """Genera documentos de nómina electrónica para todos los empleados del periodo."""
        from ...m02_motor.infrastructure.orm_models import LiquidacionEmpleadoModel
        from ...m01_maestros.infrastructure.orm_models import VinculacionModel, EmpleadoPersonaModel

        # Obtener liquidaciones del periodo
        stmt = select(LiquidacionEmpleadoModel).where(
            LiquidacionEmpleadoModel.tenant_id == tenant_id,
            LiquidacionEmpleadoModel.periodo_id == body.periodo_id,
        )
        liqs = (await session.execute(stmt)).scalars().all()
        if not liqs:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "No hay liquidaciones para este periodo")

        builder = UblBuilder(body.nit_empleador, body.software_id, body.software_pin)
        resultados = []

        for liq in liqs:
            # Obtener datos del empleado
            stmt_v = select(VinculacionModel, EmpleadoPersonaModel).join(
                EmpleadoPersonaModel, VinculacionModel.persona_id == EmpleadoPersonaModel.id
            ).where(VinculacionModel.id == liq.vinculacion_id)
            row = (await session.execute(stmt_v)).first()
            if not row:
                continue
            vinc, persona = row

            # Construir devengos y deducciones desde conceptos_calculados
            devengos = []
            deducciones = []
            for c in (liq.conceptos_calculados or []):
                code = c.get("code", "")
                val = Decimal(str(c.get("valor", "0")))
                if code.startswith("aporte_empleador:") or code == "_ibc":
                    continue
                if code.startswith("aporte_empleado:") or val < 0:
                    deducciones.append(Deduccion(codigo=code, valor=abs(val)))
                else:
                    devengos.append(Devengo(codigo=code, valor=val))

            # Crear documento
            doc = DocumentoNomina.crear(
                tenant_id=tenant_id,
                vinculacion_id=vinc.id,
                empleado_doc=persona.cedula,
                empleado_tipo_doc=persona.tipo_documento or "CC",
                devengos=devengos,
                deducciones=deducciones,
            )

            # Generar CUNE
            cune = builder.calcular_cune(
                numero=str(doc.id)[:20],
                empleado_doc=persona.cedula,
                total=doc.total(),
            )

            # Generar XML
            xml = builder.construir_xml(doc, cune)

            # Persistir
            await session.execute(text("""
                INSERT INTO nomina_electronica_dian (id, tenant_id, periodo_id, vinculacion_id,
                    tipo_documento, estado, cune, xml, total_devengos, total_deducciones, total_neto)
                VALUES (:id, :tid, :pid, :vid, :tipo, :est, :cune, :xml, :td, :tded, :tn)
                ON CONFLICT DO NOTHING
            """), {
                "id": str(doc.id), "tid": str(tenant_id), "pid": str(body.periodo_id),
                "vid": str(vinc.id), "tipo": "102", "est": "GENERADO",
                "cune": cune, "xml": xml,
                "td": str(float(liq.total_devengos)),
                "tded": str(float(liq.total_deducciones)),
                "tn": str(float(liq.neto)),
            })

            resultados.append(NEOut(
                id=doc.id, periodo_id=body.periodo_id, vinculacion_id=vinc.id,
                tipo_documento="102", estado="GENERADO", cune=cune,
                total_devengos=float(liq.total_devengos),
                total_deducciones=float(liq.total_deducciones),
                total_neto=float(liq.neto),
                fecha_generacion=datetime.now(timezone.utc).isoformat(),
            ))

        await session.commit()
        return resultados

    @router.get("/{periodo_id}", response_model=list[NEOut])
    async def listar_nomina_electronica(
        periodo_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        rows = (await session.execute(text(
            "SELECT id, periodo_id, vinculacion_id, tipo_documento, estado, cune, "
            "total_devengos, total_deducciones, total_neto, fecha_generacion "
            "FROM nomina_electronica_dian WHERE tenant_id = :tid AND periodo_id = :pid"
        ), {"tid": str(tenant_id), "pid": str(periodo_id)})).all()
        return [NEOut(
            id=r[0], periodo_id=r[1], vinculacion_id=r[2], tipo_documento=r[3],
            estado=r[4], cune=r[5], total_devengos=float(r[6] or 0),
            total_deducciones=float(r[7] or 0), total_neto=float(r[8] or 0),
            fecha_generacion=r[9].isoformat() if r[9] else "",
        ) for r in rows]

    @router.get("/{periodo_id}/{vinculacion_id}/xml")
    async def descargar_xml(
        periodo_id: UUID,
        vinculacion_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        row = (await session.execute(text(
            "SELECT xml FROM nomina_electronica_dian "
            "WHERE tenant_id = :tid AND periodo_id = :pid AND vinculacion_id = :vid LIMIT 1"
        ), {"tid": str(tenant_id), "pid": str(periodo_id), "vid": str(vinculacion_id)})).first()
        if not row or not row[0]:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "XML no encontrado")
        return Response(content=row[0], media_type="application/xml",
                       headers={"Content-Disposition": f"attachment; filename=NE_{vinculacion_id}.xml"})

    return router


get_session_dependency = _get_session
