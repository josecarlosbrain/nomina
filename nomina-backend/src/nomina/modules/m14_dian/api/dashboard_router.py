"""Router /dashboard: resumen ejecutivo de nómina."""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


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
    router = APIRouter(prefix="/dashboard", tags=["dashboard"])

    @router.get("")
    async def dashboard(
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        tid = str(tenant_id)

        # Empleados activos
        r = (await session.execute(text(
            "SELECT count(*) FROM vinculacion WHERE tenant_id = :tid AND estado IN ('ACTIVO','ACTIVA')"
        ), {"tid": tid})).scalar() or 0
        empleados_activos = r

        # Costo nómina último periodo cerrado
        r = (await session.execute(text("""
            SELECT p.fecha_inicio, p.fecha_fin,
                   COALESCE(SUM(le.total_devengos),0) as devengos,
                   COALESCE(SUM(le.total_deducciones),0) as deducciones,
                   COALESCE(SUM(le.neto),0) as neto,
                   COUNT(le.id) as empleados
            FROM periodo p
            LEFT JOIN liquidacion_empleado le ON le.periodo_id = p.id AND le.tenant_id = :tid
            WHERE p.tenant_id = :tid AND p.estado IN ('CERRADO','AUTORIZADA','APROBADO')
            GROUP BY p.id, p.fecha_inicio, p.fecha_fin
            ORDER BY p.fecha_fin DESC LIMIT 1
        """), {"tid": tid})).first()

        ultimo_periodo = None
        if r:
            ultimo_periodo = {
                "fecha_inicio": r[0].isoformat() if r[0] else None,
                "fecha_fin": r[1].isoformat() if r[1] else None,
                "total_devengos": float(r[2]),
                "total_deducciones": float(r[3]),
                "total_neto": float(r[4]),
                "empleados_liquidados": int(r[5]),
            }

        # Periodos abiertos
        r = (await session.execute(text(
            "SELECT count(*) FROM periodo WHERE tenant_id = :tid AND estado IN ('ABIERTO','PRE_NOMINA')"
        ), {"tid": tid})).scalar() or 0
        periodos_abiertos = r

        # Embargos activos
        r = (await session.execute(text(
            "SELECT count(*), COALESCE(SUM(cuota_mensual_fija),0) FROM embargo WHERE tenant_id = :tid AND estado = 'ACTIVO'"
        ), {"tid": tid})).first()
        embargos = {"activos": int(r[0]) if r else 0, "cuota_mensual_total": float(r[1]) if r else 0}

        # Libranzas activas
        r = (await session.execute(text(
            "SELECT count(*), COALESCE(SUM(valor_cuota),0) FROM libranza WHERE tenant_id = :tid AND estado = 'ACTIVA'"
        ), {"tid": tid})).first()
        libranzas = {"activas": int(r[0]) if r else 0, "cuota_mensual_total": float(r[1]) if r else 0}

        # Vacaciones pendientes (total dias)
        r = (await session.execute(text(
            "SELECT COALESCE(SUM(dias_disponibles),0) FROM saldo_vacaciones WHERE tenant_id = :tid"
        ), {"tid": tid})).scalar() or 0
        vacaciones_pendientes = float(r)

        # Provisiones último cálculo
        provisiones = {}
        try:
            r = (await session.execute(text("""
                SELECT tipo, COALESCE(SUM(valor_liquidado),0)
                FROM liquidacion_prestacion
                WHERE tenant_id = :tid
                GROUP BY tipo
            """), {"tid": tid})).all()
            provisiones = {row[0]: float(row[1]) for row in r}
        except Exception:
            pass

        # Alertas
        alertas = []
        if periodos_abiertos > 0:
            alertas.append({"tipo": "INFO", "mensaje": f"{periodos_abiertos} periodo(s) abiertos pendientes de liquidar"})
        if embargos["activos"] > 0:
            alertas.append({"tipo": "WARN", "mensaje": f"{embargos['activos']} embargo(s) activos por ${embargos['cuota_mensual_total']:,.0f}/mes"})
        if vacaciones_pendientes > 500:
            alertas.append({"tipo": "WARN", "mensaje": f"{vacaciones_pendientes:.0f} dias de vacaciones acumulados pendientes"})

        return {
            "empleados_activos": empleados_activos,
            "ultimo_periodo": ultimo_periodo,
            "periodos_abiertos": periodos_abiertos,
            "embargos": embargos,
            "libranzas": libranzas,
            "vacaciones_pendientes_dias": vacaciones_pendientes,
            "provisiones": provisiones,
            "alertas": alertas,
        }

    return router


get_session_dependency = _get_session
