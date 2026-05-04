"""M24 — Router FastAPI /provisiones.

Endpoints para calculo y consulta de provisiones mensuales:
- Cesantias, Intereses cesantias, Prima servicios, Vacaciones.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.provision_service import EmpleadoProvision, ProvisionService
from ..domain.provision import ProvisionMensual, TipoProvision


# ---------------------------------------------------------------------------
# Pydantic schemas
# ---------------------------------------------------------------------------

class CalcularProvisionesIn(BaseModel):
    periodo_id: UUID
    anio: int
    mes: int
    fecha_cierre: date


class LineaProvisionOut(BaseModel):
    vinculacion_id: UUID
    documento: str
    nombre: str
    salario_base: Decimal
    dias_laborados: int
    tipo: str
    base_calculo: Decimal
    porcentaje: Decimal
    valor_causado: Decimal
    saldo_anterior: Decimal
    pagos_mes: Decimal
    nuevo_saldo: Decimal


class TotalTipoOut(BaseModel):
    tipo: str
    total_causado: Decimal
    total_saldo: Decimal


class ProvisionResumenOut(BaseModel):
    id: UUID
    tenant_id: UUID
    periodo_id: UUID
    anio: int
    mes: int
    fecha_cierre: date
    total_causado: Decimal
    totales_por_tipo: list[TotalTipoOut]
    alertas_retirados: list[str]


class ProvisionDetalleOut(BaseModel):
    id: UUID
    tenant_id: UUID
    periodo_id: UUID
    anio: int
    mes: int
    fecha_cierre: date
    total_causado: Decimal
    totales_por_tipo: list[TotalTipoOut]
    lineas: list[LineaProvisionOut]


class ConsolidadoOut(BaseModel):
    anio: int
    mes: int
    totales_por_tipo: list[TotalTipoOut]
    total_general: Decimal


# ---------------------------------------------------------------------------
# In-memory store (same pattern as other lightweight modules)
# ---------------------------------------------------------------------------

_provisiones_store: dict[UUID, ProvisionMensual] = {}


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
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "X-Tenant-Id invalido")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _build_totales(provision: ProvisionMensual) -> list[TotalTipoOut]:
    """Construye totales agrupados por tipo de provision."""
    return [
        TotalTipoOut(
            tipo=tipo.value,
            total_causado=provision.total_por_tipo(tipo),
            total_saldo=provision.saldos_por_tipo(tipo),
        )
        for tipo in TipoProvision
    ]


# ---------------------------------------------------------------------------
# Router factory
# ---------------------------------------------------------------------------

def create_router() -> APIRouter:
    router = APIRouter(prefix="/provisiones", tags=["provisiones"])
    svc = ProvisionService()

    @router.post(
        "/calcular",
        response_model=ProvisionResumenOut,
        status_code=status.HTTP_201_CREATED,
    )
    async def calcular_provisiones(
        body: CalcularProvisionesIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> ProvisionResumenOut:
        """Calcula provisiones mensuales para todos los empleados activos."""
        from ...m01_maestros.infrastructure.orm_models import (
            EmpleadoPersonaModel,
            VinculacionModel,
        )

        # 1. Leer vinculaciones activas del tenant
        stmt = (
            select(VinculacionModel, EmpleadoPersonaModel)
            .join(
                EmpleadoPersonaModel,
                VinculacionModel.persona_id == EmpleadoPersonaModel.id,
            )
            .where(
                VinculacionModel.tenant_id == tenant_id,
                VinculacionModel.estado == "ACTIVO",
            )
        )
        rows = (await session.execute(stmt)).all()

        if not rows:
            raise HTTPException(
                status.HTTP_404_NOT_FOUND,
                "No se encontraron vinculaciones activas para este tenant",
            )

        # 2. Identificar retirados (estado RETIRADO) para verificacion
        stmt_ret = select(VinculacionModel.id).where(
            VinculacionModel.tenant_id == tenant_id,
            VinculacionModel.estado == "RETIRADO",
        )
        retirados_rows = (await session.execute(stmt_ret)).scalars().all()
        retirados_ids: set[UUID] = set(retirados_rows)

        # 3. Construir lista de EmpleadoProvision
        empleados: list[EmpleadoProvision] = []
        for vinc, persona in rows:
            salario = vinc.salario_base or Decimal("0")
            nombre_completo = f"{persona.nombres} {persona.apellidos}"
            empleados.append(
                EmpleadoProvision(
                    vinculacion_id=vinc.id,
                    documento=persona.cedula,
                    nombre=nombre_completo,
                    salario_base=salario,
                    dias_laborados=30,  # mes completo por defecto
                    saldos_anteriores={},  # sin saldos previos en primera causacion
                    pagos_mes={},  # sin pagos este mes por defecto
                )
            )

        # 4. Calcular provisiones
        provision = svc.calcular_provisiones(
            tenant_id=tenant_id,
            periodo_id=body.periodo_id,
            anio=body.anio,
            mes=body.mes,
            fecha_cierre=body.fecha_cierre,
            empleados=empleados,
        )

        # 5. Verificar retirados con saldo != 0
        alertas = svc.verificar_retirados_saldo_cero(provision, retirados_ids)

        # 6. Almacenar en memoria
        _provisiones_store[provision.id] = provision

        return ProvisionResumenOut(
            id=provision.id,
            tenant_id=provision.tenant_id,
            periodo_id=provision.periodo_id,
            anio=provision.anio,
            mes=provision.mes,
            fecha_cierre=provision.fecha_cierre,
            total_causado=provision.total_causado(),
            totales_por_tipo=_build_totales(provision),
            alertas_retirados=alertas,
        )

    @router.get("/{provision_id}", response_model=ProvisionDetalleOut)
    async def obtener_provision(
        provision_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> ProvisionDetalleOut:
        """Retorna el detalle completo de una provision calculada."""
        provision = _provisiones_store.get(provision_id)
        if provision is None or provision.tenant_id != tenant_id:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Provision no encontrada")

        lineas_out = [
            LineaProvisionOut(
                vinculacion_id=l.vinculacion_id,
                documento=l.documento,
                nombre=l.nombre,
                salario_base=l.salario_base,
                dias_laborados=l.dias_laborados,
                tipo=l.tipo.value,
                base_calculo=l.base_calculo,
                porcentaje=l.porcentaje,
                valor_causado=l.valor_causado,
                saldo_anterior=l.saldo_anterior,
                pagos_mes=l.pagos_mes,
                nuevo_saldo=l.nuevo_saldo,
            )
            for l in provision.lineas
        ]

        return ProvisionDetalleOut(
            id=provision.id,
            tenant_id=provision.tenant_id,
            periodo_id=provision.periodo_id,
            anio=provision.anio,
            mes=provision.mes,
            fecha_cierre=provision.fecha_cierre,
            total_causado=provision.total_causado(),
            totales_por_tipo=_build_totales(provision),
            lineas=lineas_out,
        )

    @router.get("/consolidado/", response_model=ConsolidadoOut)
    async def consolidado_provisiones(
        anio: int,
        mes: int,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> ConsolidadoOut:
        """Retorna consolidado de provisiones por tipo para un anio/mes."""
        # Buscar provision del periodo solicitado
        matching: list[ProvisionMensual] = [
            p
            for p in _provisiones_store.values()
            if p.tenant_id == tenant_id and p.anio == anio and p.mes == mes
        ]

        if not matching:
            raise HTTPException(
                status.HTTP_404_NOT_FOUND,
                f"No se encontraron provisiones para {anio}-{mes:02d}",
            )

        # Consolidar todas las provisiones del mes (podria haber mas de una)
        totales: dict[TipoProvision, dict[str, Decimal]] = {}
        for tipo in TipoProvision:
            totales[tipo] = {"causado": Decimal("0"), "saldo": Decimal("0")}

        for prov in matching:
            for tipo in TipoProvision:
                totales[tipo]["causado"] += prov.total_por_tipo(tipo)
                totales[tipo]["saldo"] += prov.saldos_por_tipo(tipo)

        totales_out = [
            TotalTipoOut(
                tipo=tipo.value,
                total_causado=vals["causado"],
                total_saldo=vals["saldo"],
            )
            for tipo, vals in totales.items()
        ]

        total_general = sum(t.total_causado for t in totales_out)

        return ConsolidadoOut(
            anio=anio,
            mes=mes,
            totales_por_tipo=totales_out,
            total_general=total_general,
        )

    return router


get_session_dependency = _get_session
get_tenant_dependency = _get_tenant_id
