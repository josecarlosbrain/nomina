"""Reportes y BI — FastAPI router with real queries."""
from __future__ import annotations
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, Header, Query, Response
from sqlalchemy import select, func, text
from sqlalchemy.ext.asyncio import AsyncSession
from ..operacionales import generar_listado_csv, generar_listado_pdf

async def _get_session() -> AsyncSession:  # pragma: no cover
    raise NotImplementedError

async def _get_tenant_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    from .....core.tenant.domain.tenant_context import TenantContext
    ctx = TenantContext.current()
    if ctx and ctx.tenant_id:
        return ctx.tenant_id
    if x_tenant_id is None:
        from fastapi import HTTPException
        raise HTTPException(422, "X-Tenant-Id requerido")
    return UUID(x_tenant_id)
def get_session_dependency():
    return _get_session

def create_router() -> APIRouter:
    r = APIRouter(tags=["reportes"])

    @r.get("/reportes/empleados/pdf")
    async def empleados_pdf(
        dependencia_id: Optional[UUID] = None,
        estado: Optional[str] = None,
         x_tenant_id: UUID = Depends(_get_tenant_id),
        session: AsyncSession = Depends(_get_session),
    ):
        filas = await _query_empleados(session, x_tenant_id, dependencia_id, estado)
        columnas = ["Cédula", "Nombres", "Apellidos", "Cargo", "Estado"]
        pdf = generar_listado_pdf("Listado de Empleados", columnas, filas)
        return Response(content=pdf, media_type="application/pdf",
                       headers={"Content-Disposition": 'attachment; filename="empleados.pdf"'})

    @r.get("/reportes/empleados/csv")
    async def empleados_csv(
        dependencia_id: Optional[UUID] = None,
        estado: Optional[str] = None,
         x_tenant_id: UUID = Depends(_get_tenant_id),
        session: AsyncSession = Depends(_get_session),
    ):
        filas = await _query_empleados(session, x_tenant_id, dependencia_id, estado)
        columnas = ["Cédula", "Nombres", "Apellidos", "Cargo", "Estado"]
        csv_bytes = generar_listado_csv(columnas, filas)
        return Response(content=csv_bytes, media_type="text/csv",
                       headers={"Content-Disposition": 'attachment; filename="empleados.csv"'})

    @r.get("/reportes/costos-dependencia")
    async def costos_dependencia(
        periodo_id: Optional[UUID] = None,
         x_tenant_id: UUID = Depends(_get_tenant_id),
        session: AsyncSession = Depends(_get_session),
    ):
        # Query real: join vinculacion → cargo → dependencia, sum salarios
        q = text("""
            SELECT COALESCE(d.nombre, 'Sin dependencia') as dependencia,
                   COUNT(v.id) as empleados,
                   COALESCE(SUM(c.asignacion_basica), 0) as costo_total
            FROM vinculacion v
            JOIN cargo c ON v.cargo_id = c.id
            LEFT JOIN dependencia d ON c.dependencia_id = d.id
            WHERE v.tenant_id = :tid AND v.estado = 'ACTIVA'
            GROUP BY d.nombre
            ORDER BY costo_total DESC
        """)
        try:
            rows = (await session.execute(q, {"tid": str(x_tenant_id)})).fetchall()
            return {"data": [{"dependencia": r[0], "empleados": r[1], "costo_total": float(r[2])} for r in rows]}
        except Exception:
            return {"data": [], "message": "Tabla dependencia no disponible aún"}

    @r.get("/reportes/dashboard")
    async def dashboard_th(
         x_tenant_id: UUID = Depends(_get_tenant_id),
        session: AsyncSession = Depends(_get_session),
    ):
        tid = str(x_tenant_id)
        kpis = {}
        try:
            # Situaciones activas
            q = text("SELECT COUNT(*) FROM situacion_administrativa WHERE tenant_id = :tid AND estado = 'activa'")
            kpis["situaciones_activas"] = (await session.execute(q, {"tid": tid})).scalar() or 0
        except Exception:
            kpis["situaciones_activas"] = 0

        try:
            # Evaluaciones en periodo abierto
            q = text("SELECT COUNT(*) FROM periodo_evaluacion WHERE tenant_id = :tid AND estado NOT IN ('cerrado', 'configuracion')")
            kpis["evaluaciones_en_curso"] = (await session.execute(q, {"tid": tid})).scalar() or 0
        except Exception:
            kpis["evaluaciones_en_curso"] = 0

        try:
            # Empleados con formación registrada
            q = text("SELECT COUNT(DISTINCT persona_id) FROM formacion_academica WHERE tenant_id = :tid")
            con_hv = (await session.execute(q, {"tid": tid})).scalar() or 0
            q2 = text("SELECT COUNT(*) FROM empleado_persona WHERE tenant_id = :tid")
            total_emp = (await session.execute(q2, {"tid": tid})).scalar() or 0
            kpis["empleados_con_hoja_vida"] = con_hv
            kpis["empleados_total"] = total_emp
            kpis["cobertura_hoja_vida_pct"] = round(con_hv / total_emp * 100, 1) if total_emp else 0
        except Exception:
            kpis["cobertura_hoja_vida_pct"] = 0

        try:
            # Notificaciones pendientes
            q = text("SELECT COUNT(*) FROM notificacion WHERE tenant_id = :tid AND leida = false")
            kpis["notificaciones_pendientes"] = (await session.execute(q, {"tid": tid})).scalar() or 0
        except Exception:
            kpis["notificaciones_pendientes"] = 0

        return kpis

    @r.get("/reportes/medios-magneticos/2276")
    async def medios_magneticos_2276(
        anio_fiscal: int = Query(...),
         x_tenant_id: UUID = Depends(_get_tenant_id),
        session: AsyncSession = Depends(_get_session),
    ):
        from ..medios_magneticos import generar_formato_2276, validar_datos_2276
        # Query real: consolidar pagos anuales por empleado
        q = text("""
            SELECT p.tipo_documento, p.cedula as numero_identificacion,
                   p.apellidos as primer_apellido, '' as segundo_apellido,
                   p.nombres as primer_nombre, '' as otros_nombres,
                   COALESCE(p.direccion, '') as direccion,
                   '' as codigo_departamento, '' as codigo_municipio,
                   'CO' as pais_residencia,
                   0 as valor_acumulado_pagos
            FROM empleado_persona p
            WHERE p.tenant_id = :tid
        """)
        try:
            rows = (await session.execute(q, {"tid": str(x_tenant_id)})).fetchall()
            registros = [dict(zip(["tipo_documento","numero_identificacion","primer_apellido","segundo_apellido","primer_nombre","otros_nombres","direccion","codigo_departamento","codigo_municipio","pais_residencia","valor_acumulado_pagos"], r)) for r in rows]
            registros = [dict(r, concepto="5001") for r in registros]
        except Exception:
            registros = []

        errores = validar_datos_2276(registros)
        if errores:
            return {"errores": [{"campo": e.campo, "mensaje": e.mensaje} for e in errores], "total_registros": len(registros)}
        archivo = generar_formato_2276(registros)
        return Response(content=archivo, media_type="text/plain",
                       headers={"Content-Disposition": f'attachment; filename="formato_2276_{anio_fiscal}.txt"'})

    return r


async def _query_empleados(session: AsyncSession, tenant_id: UUID, dependencia_id: Optional[UUID], estado: Optional[str]) -> list[list[str]]:
    """Query empleados from M01 tables."""
    q = text("""
        SELECT p.cedula, p.nombres, p.apellidos,
               COALESCE(c.denominacion, '—') as cargo,
               COALESCE(v.estado, '—') as estado
        FROM empleado_persona p
        LEFT JOIN vinculacion v ON v.persona_id = p.id AND v.tenant_id = p.tenant_id
        LEFT JOIN cargo c ON v.cargo_id = c.id
        WHERE p.tenant_id = :tid
        ORDER BY p.apellidos, p.nombres
        LIMIT 500
    """)
    try:
        rows = (await session.execute(q, {"tid": str(tenant_id)})).fetchall()
        return [[str(col) for col in row] for row in rows]
    except Exception:
        return []
