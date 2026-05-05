"""Reportes y BI — FastAPI router."""
from __future__ import annotations
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, Header, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession
from ..operacionales import generar_listado_csv, generar_listado_pdf

async def _get_session() -> AsyncSession:  # pragma: no cover
    raise NotImplementedError
def get_session_dependency():
    return _get_session

def create_router() -> APIRouter:
    r = APIRouter(tags=["reportes"])

    @r.get("/reportes/empleados/pdf")
    async def empleados_pdf(
        dependencia_id: Optional[UUID] = None,
        estado: Optional[str] = None,
        x_tenant_id: UUID = Header(...),
        session: AsyncSession = Depends(_get_session),
    ):
        # Stub: query real requiere join con M01 + estructura
        columnas = ["Cédula", "Nombres", "Apellidos", "Cargo", "Dependencia", "Estado"]
        filas = []  # Populated from DB in real implementation
        pdf = generar_listado_pdf("Listado de Empleados", columnas, filas)
        return Response(content=pdf, media_type="application/pdf",
                       headers={"Content-Disposition": 'attachment; filename="empleados.pdf"'})

    @r.get("/reportes/empleados/csv")
    async def empleados_csv(
        dependencia_id: Optional[UUID] = None,
        x_tenant_id: UUID = Header(...),
        session: AsyncSession = Depends(_get_session),
    ):
        columnas = ["Cédula", "Nombres", "Apellidos", "Cargo", "Dependencia", "Estado"]
        filas = []
        csv_bytes = generar_listado_csv(columnas, filas)
        return Response(content=csv_bytes, media_type="text/csv",
                       headers={"Content-Disposition": 'attachment; filename="empleados.csv"'})

    @r.get("/reportes/costos-dependencia")
    async def costos_dependencia(
        periodo_id: Optional[UUID] = None,
        x_tenant_id: UUID = Header(...),
        session: AsyncSession = Depends(_get_session),
    ):
        # Stub: requires cross-query to M17 periodo + nomina data
        return {"data": [], "message": "Implementación completa requiere datos de nómina"}

    @r.get("/reportes/dashboard")
    async def dashboard_th(
        x_tenant_id: UUID = Header(...),
        session: AsyncSession = Depends(_get_session),
    ):
        # Stub: KPIs from all modules
        return {
            "evaluaciones_completadas_pct": 0,
            "dotacion_cumplimiento_pct": 0,
            "situaciones_activas": 0,
            "vacantes": 0,
            "empleados_sin_hoja_vida": 0,
        }

    @r.get("/reportes/medios-magneticos/2276")
    async def medios_magneticos_2276(
        anio_fiscal: int = Query(...),
        x_tenant_id: UUID = Header(...),
        session: AsyncSession = Depends(_get_session),
    ):
        # Stub: requires consolidation of annual payroll data
        from ..medios_magneticos import generar_formato_2276, validar_datos_2276
        registros = []  # Populated from DB
        errores = validar_datos_2276(registros)
        if errores:
            return {"errores": [{"campo": e.campo, "mensaje": e.mensaje} for e in errores]}
        archivo = generar_formato_2276(registros)
        return Response(content=archivo, media_type="text/plain",
                       headers={"Content-Disposition": f'attachment; filename="formato_2276_{anio_fiscal}.txt"'})

    return r
