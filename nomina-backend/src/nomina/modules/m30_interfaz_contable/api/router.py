"""M30 -- Router FastAPI /interfaz-contable."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.interfaz_service import InterfazContableService
from ..domain.asiento import (
    AsientoContable,
    EstadoAsiento,
    InterfazContableError,
    TipoAsiento,
)


# ---------------------------------------------------------------------------
# Request / Response schemas
# ---------------------------------------------------------------------------

class GenerarAsientoIn(BaseModel):
    periodo_id: UUID


class LineaAsientoOut(BaseModel):
    cuenta: str
    centro_costo: str
    tercero_doc: str
    concepto: str
    debito: float
    credito: float


class AsientoResumenOut(BaseModel):
    id: UUID
    tenant_id: UUID
    periodo_id: UUID
    tipo: str
    fecha: date
    descripcion: str
    estado: str
    total_debitos: float
    total_creditos: float
    cuadrado: bool
    n_lineas: int


class AsientoDetalleOut(BaseModel):
    id: UUID
    tenant_id: UUID
    periodo_id: UUID
    tipo: str
    fecha: date
    descripcion: str
    estado: str
    total_debitos: float
    total_creditos: float
    cuadrado: bool
    lineas: list[LineaAsientoOut]


# ---------------------------------------------------------------------------
# In-memory store (per-process; production would use a DB table)
# ---------------------------------------------------------------------------

_asientos_store: dict[UUID, AsientoContable] = {}


def _store_asiento(asiento: AsientoContable) -> None:
    _asientos_store[asiento.id] = asiento


def _get_asiento(asiento_id: UUID) -> AsientoContable | None:
    return _asientos_store.get(asiento_id)


def _get_asientos_periodo(periodo_id: UUID) -> list[AsientoContable]:
    return [a for a in _asientos_store.values() if a.periodo_id == periodo_id]


# ---------------------------------------------------------------------------
# Serializers
# ---------------------------------------------------------------------------

def _to_resumen(a: AsientoContable) -> AsientoResumenOut:
    return AsientoResumenOut(
        id=a.id,
        tenant_id=a.tenant_id,
        periodo_id=a.periodo_id,
        tipo=a.tipo.value,
        fecha=a.fecha,
        descripcion=a.descripcion,
        estado=a.estado.value,
        total_debitos=float(a.total_debitos()),
        total_creditos=float(a.total_creditos()),
        cuadrado=a.esta_cuadrado(),
        n_lineas=len(a.lineas),
    )


def _to_detalle(a: AsientoContable) -> AsientoDetalleOut:
    return AsientoDetalleOut(
        id=a.id,
        tenant_id=a.tenant_id,
        periodo_id=a.periodo_id,
        tipo=a.tipo.value,
        fecha=a.fecha,
        descripcion=a.descripcion,
        estado=a.estado.value,
        total_debitos=float(a.total_debitos()),
        total_creditos=float(a.total_creditos()),
        cuadrado=a.esta_cuadrado(),
        lineas=[
            LineaAsientoOut(
                cuenta=ln.cuenta,
                centro_costo=ln.centro_costo,
                tercero_doc=ln.tercero_doc,
                concepto=ln.concepto,
                debito=float(ln.debito),
                credito=float(ln.credito),
            )
            for ln in a.lineas
        ],
    )


# ---------------------------------------------------------------------------
# Dependencies (same pattern as other modules)
# ---------------------------------------------------------------------------

async def _get_session() -> AsyncSession:  # pragma: no cover -- overridden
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
# Router factory
# ---------------------------------------------------------------------------

def create_router() -> APIRouter:
    router = APIRouter(prefix="/interfaz-contable", tags=["interfaz-contable"])
    svc = InterfazContableService()

    # ------------------------------------------------------------------
    # Helper: leer liquidaciones del periodo (ultima version por empleado)
    # ------------------------------------------------------------------

    async def _leer_liquidaciones(
        periodo_id: UUID,
        tenant_id: UUID,
        session: AsyncSession,
    ) -> list[dict]:
        """Lee las liquidaciones mas recientes por empleado para un periodo,
        enriquecidas con centro_costo y cedula de la vinculacion.
        """
        from sqlalchemy import select
        from ...m02_motor.infrastructure.orm_models import LiquidacionEmpleadoModel
        from ...m01_maestros.infrastructure.orm_models import (
            VinculacionModel,
            EmpleadoPersonaModel,
        )

        # Subquery: ultima snapshot_version por vinculacion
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
                VinculacionModel.centro_costo,
                EmpleadoPersonaModel.cedula,
            )
            .join(
                latest,
                (LiquidacionEmpleadoModel.vinculacion_id == latest.c.vinculacion_id)
                & (LiquidacionEmpleadoModel.snapshot_version == latest.c.snapshot_version),
            )
            .join(
                VinculacionModel,
                LiquidacionEmpleadoModel.vinculacion_id == VinculacionModel.id,
            )
            .join(
                EmpleadoPersonaModel,
                VinculacionModel.persona_id == EmpleadoPersonaModel.id,
            )
            .where(
                LiquidacionEmpleadoModel.tenant_id == tenant_id,
                LiquidacionEmpleadoModel.periodo_id == periodo_id,
            )
        )
        rows = (await session.execute(stmt)).all()

        if not rows:
            raise HTTPException(
                status.HTTP_404_NOT_FOUND,
                f"No hay liquidaciones para el periodo {periodo_id}",
            )

        result: list[dict] = []
        for liq, centro_costo, cedula in rows:
            result.append({
                "vinculacion_id": str(liq.vinculacion_id),
                "centro_costo": centro_costo or "0000",
                "tercero_doc": cedula or "",
                "neto": float(liq.neto),
                "total_devengos": float(liq.total_devengos),
                "total_deducciones": float(liq.total_deducciones),
                "conceptos_calculados": liq.conceptos_calculados or [],
            })

        return result

    # ------------------------------------------------------------------
    # Helper: construir aportes SS/parafiscales desde liquidaciones
    # ------------------------------------------------------------------

    def _extraer_aportes_ss(liquidaciones: list[dict]) -> list[dict]:
        """Extrae aportes de seguridad social (empleador) desde conceptos calculados."""
        aportes: list[dict] = []
        for liq in liquidaciones:
            aporte: dict = {
                "centro_costo": liq.get("centro_costo", "0000"),
                "tercero_doc": liq.get("tercero_doc", ""),
                "salud_empleador": 0,
                "pension_empleador": 0,
                "arl": 0,
            }
            for concepto in liq.get("conceptos_calculados", []):
                code = concepto.get("code", "")
                valor = abs(float(concepto.get("valor", 0)))
                if code == "aporte_empleador:salud" or code == "SALUD_EMPLEADOR":
                    aporte["salud_empleador"] = valor
                elif code == "aporte_empleador:pension" or code == "PENSION_EMPLEADOR":
                    aporte["pension_empleador"] = valor
                elif code == "aporte_empleador:arl" or code == "ARL_EMPLEADOR":
                    aporte["arl"] = valor
            # Solo agregar si hay al menos un aporte
            if any(aporte[k] > 0 for k in ("salud_empleador", "pension_empleador", "arl")):
                aportes.append(aporte)
        return aportes

    def _extraer_parafiscales(liquidaciones: list[dict]) -> list[dict]:
        """Extrae aportes parafiscales desde conceptos calculados."""
        aportes: list[dict] = []
        for liq in liquidaciones:
            aporte: dict = {
                "centro_costo": liq.get("centro_costo", "0000"),
                "tercero_doc": liq.get("tercero_doc", ""),
                "sena": 0,
                "icbf": 0,
                "ccf": 0,
            }
            for concepto in liq.get("conceptos_calculados", []):
                code = concepto.get("code", "")
                valor = abs(float(concepto.get("valor", 0)))
                if code == "aporte_empleador:sena" or code == "SENA":
                    aporte["sena"] = valor
                elif code == "aporte_empleador:icbf" or code == "ICBF":
                    aporte["icbf"] = valor
                elif code == "aporte_empleador:ccf" or code == "CCF":
                    aporte["ccf"] = valor
            if any(aporte[k] > 0 for k in ("sena", "icbf", "ccf")):
                aportes.append(aporte)
        return aportes

    def _extraer_provisiones(liquidaciones: list[dict]) -> list[dict]:
        """Extrae provisiones de prestaciones sociales desde conceptos calculados."""
        provisiones: list[dict] = []
        for liq in liquidaciones:
            prov: dict = {
                "centro_costo": liq.get("centro_costo", "0000"),
                "tercero_doc": liq.get("tercero_doc", ""),
                "cesantias": 0,
                "intereses_cesantias": 0,
                "prima": 0,
                "vacaciones": 0,
            }
            for concepto in liq.get("conceptos_calculados", []):
                code = concepto.get("code", "")
                valor = abs(float(concepto.get("valor", 0)))
                if code in ("PROV_CESANTIAS", "CESANTIAS_PROV"):
                    prov["cesantias"] = valor
                elif code in ("PROV_INTERESES_CESANTIAS", "INTERESES_CESANTIAS_PROV"):
                    prov["intereses_cesantias"] = valor
                elif code in ("PROV_PRIMA", "PRIMA_PROV"):
                    prov["prima"] = valor
                elif code in ("PROV_VACACIONES", "VACACIONES_PROV"):
                    prov["vacaciones"] = valor
            if any(prov[k] > 0 for k in ("cesantias", "intereses_cesantias", "prima", "vacaciones")):
                provisiones.append(prov)
        return provisiones

    # ------------------------------------------------------------------
    # Endpoints
    # ------------------------------------------------------------------

    @router.post("/nomina", response_model=AsientoResumenOut, status_code=status.HTTP_201_CREATED)
    async def generar_asiento_nomina(
        body: GenerarAsientoIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> AsientoResumenOut:
        """Genera asiento contable de nomina desde las liquidaciones del periodo."""
        liquidaciones = await _leer_liquidaciones(body.periodo_id, tenant_id, session)
        try:
            asiento = svc.generar_asiento_nomina(
                tenant_id=tenant_id,
                periodo_id=body.periodo_id,
                fecha=date.today(),
                liquidaciones=liquidaciones,
            )
        except InterfazContableError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))

        _store_asiento(asiento)
        return _to_resumen(asiento)

    @router.post("/seguridad-social", response_model=AsientoResumenOut, status_code=status.HTTP_201_CREATED)
    async def generar_asiento_seguridad_social(
        body: GenerarAsientoIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> AsientoResumenOut:
        """Genera asiento contable de seguridad social desde las liquidaciones del periodo."""
        liquidaciones = await _leer_liquidaciones(body.periodo_id, tenant_id, session)
        aportes = _extraer_aportes_ss(liquidaciones)
        if not aportes:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_ENTITY,
                "No se encontraron aportes de seguridad social en las liquidaciones",
            )
        try:
            asiento = svc.generar_asiento_seguridad_social(
                tenant_id=tenant_id,
                periodo_id=body.periodo_id,
                fecha=date.today(),
                aportes=aportes,
            )
        except InterfazContableError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))

        _store_asiento(asiento)
        return _to_resumen(asiento)

    @router.post("/parafiscales", response_model=AsientoResumenOut, status_code=status.HTTP_201_CREATED)
    async def generar_asiento_parafiscales(
        body: GenerarAsientoIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> AsientoResumenOut:
        """Genera asiento contable de parafiscales desde las liquidaciones del periodo."""
        liquidaciones = await _leer_liquidaciones(body.periodo_id, tenant_id, session)
        aportes = _extraer_parafiscales(liquidaciones)
        if not aportes:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_ENTITY,
                "No se encontraron aportes parafiscales en las liquidaciones",
            )
        try:
            asiento = svc.generar_asiento_parafiscales(
                tenant_id=tenant_id,
                periodo_id=body.periodo_id,
                fecha=date.today(),
                aportes=aportes,
            )
        except InterfazContableError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))

        _store_asiento(asiento)
        return _to_resumen(asiento)

    @router.post("/provisiones", response_model=AsientoResumenOut, status_code=status.HTTP_201_CREATED)
    async def generar_asiento_provisiones(
        body: GenerarAsientoIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> AsientoResumenOut:
        """Genera asiento contable de provisiones desde las liquidaciones del periodo."""
        liquidaciones = await _leer_liquidaciones(body.periodo_id, tenant_id, session)
        provisiones = _extraer_provisiones(liquidaciones)
        if not provisiones:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_ENTITY,
                "No se encontraron provisiones en las liquidaciones",
            )
        try:
            asiento = svc.generar_asiento_provisiones(
                tenant_id=tenant_id,
                periodo_id=body.periodo_id,
                fecha=date.today(),
                provisiones=provisiones,
            )
        except InterfazContableError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))

        _store_asiento(asiento)
        return _to_resumen(asiento)

    @router.get("/periodo/{periodo_id}", response_model=list[AsientoResumenOut])
    async def listar_asientos_periodo(
        periodo_id: UUID,
        _session: AsyncSession = Depends(_get_session),
        _tenant_id: UUID = Depends(_get_tenant_id),
    ) -> list[AsientoResumenOut]:
        """Lista todos los asientos contables generados para un periodo."""
        asientos = _get_asientos_periodo(periodo_id)
        return [_to_resumen(a) for a in asientos]

    @router.get("/{asiento_id}", response_model=AsientoDetalleOut)
    async def obtener_asiento(
        asiento_id: UUID,
        _session: AsyncSession = Depends(_get_session),
        _tenant_id: UUID = Depends(_get_tenant_id),
    ) -> AsientoDetalleOut:
        """Retorna el detalle completo de un asiento contable."""
        asiento = _get_asiento(asiento_id)
        if asiento is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Asiento no encontrado")
        return _to_detalle(asiento)

    @router.get("/{asiento_id}/csv")
    async def descargar_csv(
        asiento_id: UUID,
        _session: AsyncSession = Depends(_get_session),
        _tenant_id: UUID = Depends(_get_tenant_id),
    ) -> PlainTextResponse:
        """Descarga un asiento contable en formato CSV (pipe-delimited)."""
        asiento = _get_asiento(asiento_id)
        if asiento is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Asiento no encontrado")

        csv_content = svc.serializar_csv(asiento)
        filename = f"asiento_{asiento.tipo.value}_{asiento.periodo_id}.csv"
        return PlainTextResponse(
            content=csv_content,
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    return router


get_session_dependency = _get_session
get_tenant_dependency = _get_tenant_id
