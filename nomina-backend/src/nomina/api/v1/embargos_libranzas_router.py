"""Routers REST para embargos (M11) y libranzas (M10).

Ambas entidades se asocian a empleados vía ``vinculacion_id``. Endpoints:
- /api/v1/embargos                          (GET con ?vinculacion_id, POST)
- /api/v1/embargos/{id}                     (GET, PATCH estado)
- /api/v1/libranzas                         (GET con ?vinculacion_id, POST)
- /api/v1/libranzas/{id}                    (GET, PATCH estado)
"""
from __future__ import annotations

from datetime import date as DateType
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from ...modules.m10_libranzas.infrastructure.orm import LibranzaModel, LibranzaRepository
from ...modules.m11_embargos.infrastructure.orm import EmbargoModel, EmbargoRepository, JuzgadoModel, JuzgadoRepository


# ----- deps -----


async def _get_session() -> AsyncSession:  # pragma: no cover
    raise NotImplementedError


async def _get_tenant_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    from ...core.tenant.domain.tenant_context import TenantContext

    ctx = TenantContext.current()
    if ctx is not None and ctx.tenant_id is not None:
        return ctx.tenant_id
    if x_tenant_id is None:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "X-Tenant-Id requerido")
    try:
        return UUID(x_tenant_id)
    except ValueError:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "X-Tenant-Id inválido")


# ----- Schemas Juzgado -----


class JuzgadoIn(BaseModel):
    nombre: str
    ciudad: str
    tipo: str  # CIVIL, FAMILIA, LABORAL, PENAL


class JuzgadoOut(BaseModel):
    id: UUID
    nombre: str
    ciudad: str
    tipo: str


# ----- Schemas Embargo -----


class EmbargoIn(BaseModel):
    vinculacion_id: UUID
    categoria: str  # ALIMENTOS_MENORES / ALIMENTOS_OTROS / COOPERATIVAS / ORDINARIO
    monto_total: float
    cuota_mensual_fija: float | None = None
    cuenta_judicial: str
    numero_proceso: str
    despacho: str
    fecha_auto: DateType
    fecha_notificacion: DateType | None = None
    oficio_digital_hash: str = Field(..., min_length=64, max_length=64)
    incluye_primas: bool = False
    incluye_liquidacion: bool = False
    juzgado_id: UUID | None = None
    demandante_nombre: str | None = None
    estado: str = "REGISTRADO"


class EmbargoOut(BaseModel):
    id: UUID
    vinculacion_id: UUID
    categoria: str
    estado: str
    monto_total: float
    monto_pagado: float
    cuota_mensual_fija: float | None
    cuenta_judicial: str
    numero_proceso: str
    despacho: str
    fecha_auto: DateType
    fecha_notificacion: DateType | None
    oficio_digital_hash: str
    incluye_primas: bool
    incluye_liquidacion: bool
    juzgado_id: UUID | None
    demandante_nombre: str | None


def _embargo_out(r: EmbargoModel) -> EmbargoOut:
    return EmbargoOut(
        id=r.id,
        vinculacion_id=r.vinculacion_id,
        categoria=r.categoria,
        estado=r.estado,
        monto_total=float(r.monto_total),
        monto_pagado=float(r.monto_pagado),
        cuota_mensual_fija=float(r.cuota_mensual_fija) if r.cuota_mensual_fija is not None else None,
        cuenta_judicial=r.cuenta_judicial,
        numero_proceso=r.numero_proceso,
        despacho=r.despacho,
        fecha_auto=r.fecha_auto,
        fecha_notificacion=r.fecha_notificacion,
        oficio_digital_hash=r.oficio_digital_hash,
        incluye_primas=r.incluye_primas,
        incluye_liquidacion=r.incluye_liquidacion,
        juzgado_id=r.juzgado_id,
        demandante_nombre=r.demandante_nombre,
    )


class PagoEmbargoOut(BaseModel):
    periodo_id: UUID
    monto_aplicado: float
    fecha: DateType | None = None


class EstadoCuentaEmbargoOut(BaseModel):
    embargo: EmbargoOut
    monto_total: float
    total_pagado: float
    saldo_pendiente: float
    porcentaje_avance: float
    pagos: list[PagoEmbargoOut]


class CambioEstadoIn(BaseModel):
    estado: str


# ----- Schemas Estado de Cuenta Libranza -----


class CuotaDetalleOut(BaseModel):
    numero: int
    fecha_estimada: DateType
    valor: float
    estado: str  # PAGADA | PENDIENTE


class EstadoCuentaOut(BaseModel):
    libranza: "LibranzaOut"
    valor_total: float
    total_pagado: float
    saldo_pendiente: float
    cuotas_totales: int
    cuotas_pagadas: int
    cuotas_pendientes: int
    porcentaje_avance: float
    cuotas: list[CuotaDetalleOut]


# ----- Schemas Libranza -----


class LibranzaIn(BaseModel):
    vinculacion_id: UUID
    numero_operadora: str
    codigo_runeol: str | None = None
    operadora_nombre: str
    tipo_cuota: str  # FIJA / VARIABLE
    valor_cuota: float
    cuotas_totales: int
    fecha_primera_cuota: DateType
    periodicidad: str = "MENSUAL"
    cuenta_bancaria: str
    autorizacion_hash: str = Field(..., min_length=64, max_length=64)
    fecha_registro: DateType


class LibranzaOut(BaseModel):
    id: UUID
    vinculacion_id: UUID
    numero_operadora: str
    codigo_runeol: str | None
    operadora_nombre: str
    tipo_cuota: str
    valor_cuota: float
    cuotas_totales: int
    cuotas_pagadas: int
    fecha_primera_cuota: DateType
    periodicidad: str
    cuenta_bancaria: str
    autorizacion_hash: str
    estado: str
    fecha_registro: DateType


def _libranza_out(r: LibranzaModel) -> LibranzaOut:
    return LibranzaOut(
        id=r.id,
        vinculacion_id=r.vinculacion_id,
        numero_operadora=r.numero_operadora,
        codigo_runeol=r.codigo_runeol,
        operadora_nombre=r.operadora_nombre,
        tipo_cuota=r.tipo_cuota,
        valor_cuota=float(r.valor_cuota),
        cuotas_totales=r.cuotas_totales,
        cuotas_pagadas=r.cuotas_pagadas,
        fecha_primera_cuota=r.fecha_primera_cuota,
        periodicidad=r.periodicidad,
        cuenta_bancaria=r.cuenta_bancaria,
        autorizacion_hash=r.autorizacion_hash,
        estado=r.estado,
        fecha_registro=r.fecha_registro,
    )


# ----- Router -----


def create_router() -> APIRouter:
    router = APIRouter(tags=["embargos / libranzas"])

    # =========== Juzgados ===========

    @router.get("/juzgados", response_model=list[JuzgadoOut])
    async def listar_juzgados(
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = JuzgadoRepository(session, tenant_id)
        rows = await repo.list_all()
        return [JuzgadoOut(id=r.id, nombre=r.nombre, ciudad=r.ciudad, tipo=r.tipo) for r in rows]

    @router.post("/juzgados", response_model=JuzgadoOut, status_code=status.HTTP_201_CREATED)
    async def crear_juzgado(
        body: JuzgadoIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = JuzgadoRepository(session, tenant_id)
        row = await repo.add(nombre=body.nombre, ciudad=body.ciudad, tipo=body.tipo)
        await session.commit()
        return JuzgadoOut(id=row.id, nombre=row.nombre, ciudad=row.ciudad, tipo=row.tipo)

    @router.delete("/juzgados/{juzgado_id}", status_code=status.HTTP_204_NO_CONTENT)
    async def eliminar_juzgado(
        juzgado_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = JuzgadoRepository(session, tenant_id)
        if not await repo.delete(juzgado_id):
            raise HTTPException(status.HTTP_404_NOT_FOUND, "juzgado no encontrado")
        await session.commit()

    # =========== Embargos ===========

    @router.get("/embargos", response_model=list[EmbargoOut])
    async def listar_embargos(
        vinculacion_id: UUID | None = None,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = EmbargoRepository(session, tenant_id)
        rows = (
            await repo.list_by_vinculacion(vinculacion_id)
            if vinculacion_id
            else await repo.list_all()
        )
        return [_embargo_out(r) for r in rows]

    @router.post("/embargos", response_model=EmbargoOut, status_code=status.HTTP_201_CREATED)
    async def crear_embargo(
        body: EmbargoIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = EmbargoRepository(session, tenant_id)
        try:
            row = await repo.add(
                vinculacion_id=body.vinculacion_id,
                categoria=body.categoria,
                estado=body.estado,
                monto_total=Decimal(str(body.monto_total)),
                monto_pagado=Decimal("0"),
                cuota_mensual_fija=Decimal(str(body.cuota_mensual_fija)) if body.cuota_mensual_fija else None,
                cuenta_judicial=body.cuenta_judicial,
                numero_proceso=body.numero_proceso,
                despacho=body.despacho,
                fecha_auto=body.fecha_auto,
                fecha_notificacion=body.fecha_notificacion,
                oficio_digital_hash=body.oficio_digital_hash,
                incluye_primas=body.incluye_primas,
                incluye_liquidacion=body.incluye_liquidacion,
                juzgado_id=body.juzgado_id,
                demandante_nombre=body.demandante_nombre,
            )
        except Exception as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))
        await session.commit()
        return _embargo_out(row)

    @router.get("/embargos/{embargo_id}", response_model=EmbargoOut)
    async def obtener_embargo(
        embargo_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        row = await EmbargoRepository(session, tenant_id).get(embargo_id)
        if row is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "embargo no encontrado")
        return _embargo_out(row)

    @router.patch("/embargos/{embargo_id}/estado", response_model=EmbargoOut)
    async def cambiar_estado_embargo(
        embargo_id: UUID,
        body: CambioEstadoIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        row = await EmbargoRepository(session, tenant_id).cambiar_estado(embargo_id, body.estado)
        if row is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "embargo no encontrado")
        await session.commit()
        return _embargo_out(row)

    @router.get("/embargos/{embargo_id}/estado-cuenta", response_model=EstadoCuentaEmbargoOut)
    async def estado_cuenta_embargo(
        embargo_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = EmbargoRepository(session, tenant_id)
        row = await repo.get(embargo_id)
        if row is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "embargo no encontrado")

        # Buscar comprobantes de pago
        from sqlalchemy import select as _sel
        from ...modules.m11_embargos.infrastructure.orm import ComprobanteEmbargoModel
        stmt = (
            _sel(ComprobanteEmbargoModel)
            .where(
                ComprobanteEmbargoModel.tenant_id == tenant_id,
                ComprobanteEmbargoModel.embargo_id == embargo_id,
            )
            .order_by(ComprobanteEmbargoModel.created_at)
        )
        comprobantes = (await session.execute(stmt)).scalars().all()

        pagos = [
            PagoEmbargoOut(
                periodo_id=c.periodo_id,
                monto_aplicado=float(c.monto_aplicado),
                fecha=c.created_at.date() if c.created_at else None,
            )
            for c in comprobantes
        ]

        monto_total = float(row.monto_total)
        total_pagado = float(row.monto_pagado)
        saldo = max(0.0, monto_total - total_pagado)
        avance = (total_pagado / monto_total * 100) if monto_total > 0 else 0

        return EstadoCuentaEmbargoOut(
            embargo=_embargo_out(row),
            monto_total=monto_total,
            total_pagado=total_pagado,
            saldo_pendiente=saldo,
            porcentaje_avance=round(avance, 2),
            pagos=pagos,
        )

    # =========== Libranzas ===========

    @router.get("/libranzas", response_model=list[LibranzaOut])
    async def listar_libranzas(
        vinculacion_id: UUID | None = None,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = LibranzaRepository(session, tenant_id)
        rows = (
            await repo.list_by_vinculacion(vinculacion_id)
            if vinculacion_id
            else await repo.list_all()
        )
        return [_libranza_out(r) for r in rows]

    @router.post("/libranzas", response_model=LibranzaOut, status_code=status.HTTP_201_CREATED)
    async def crear_libranza(
        body: LibranzaIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = LibranzaRepository(session, tenant_id)
        try:
            row = await repo.add(
                vinculacion_id=body.vinculacion_id,
                numero_operadora=body.numero_operadora,
                codigo_runeol=body.codigo_runeol,
                operadora_nombre=body.operadora_nombre,
                tipo_cuota=body.tipo_cuota,
                valor_cuota=Decimal(str(body.valor_cuota)),
                cuotas_totales=body.cuotas_totales,
                cuotas_pagadas=0,
                fecha_primera_cuota=body.fecha_primera_cuota,
                periodicidad=body.periodicidad,
                cuenta_bancaria=body.cuenta_bancaria,
                autorizacion_hash=body.autorizacion_hash,
                estado="ACTIVA",
                fecha_registro=body.fecha_registro,
            )
        except Exception as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))
        await session.commit()
        return _libranza_out(row)

    @router.get("/libranzas/{libranza_id}", response_model=LibranzaOut)
    async def obtener_libranza(
        libranza_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        row = await LibranzaRepository(session, tenant_id).get(libranza_id)
        if row is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "libranza no encontrada")
        return _libranza_out(row)

    @router.patch("/libranzas/{libranza_id}/estado", response_model=LibranzaOut)
    async def cambiar_estado_libranza(
        libranza_id: UUID,
        body: CambioEstadoIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        row = await LibranzaRepository(session, tenant_id).cambiar_estado(libranza_id, body.estado)
        if row is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "libranza no encontrada")
        await session.commit()
        return _libranza_out(row)

    @router.get("/libranzas/{libranza_id}/estado-cuenta", response_model=EstadoCuentaOut)
    async def estado_cuenta_libranza(
        libranza_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        row = await LibranzaRepository(session, tenant_id).get(libranza_id)
        if row is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "libranza no encontrada")

        from dateutil.relativedelta import relativedelta

        valor_cuota = float(row.valor_cuota)
        cuotas_pagadas = row.cuotas_pagadas
        cuotas_totales = row.cuotas_totales
        cuotas_pend = max(0, cuotas_totales - cuotas_pagadas)
        valor_total = valor_cuota * cuotas_totales
        total_pagado = valor_cuota * cuotas_pagadas
        saldo_pend = valor_cuota * cuotas_pend

        periodicidad = row.periodicidad
        if periodicidad in ("QUINCENAL_PRIMERA", "QUINCENAL_SEGUNDA"):
            delta = relativedelta(days=15)
        else:
            delta = relativedelta(months=1)

        cuotas: list[CuotaDetalleOut] = []
        fecha = row.fecha_primera_cuota
        for i in range(1, cuotas_totales + 1):
            cuotas.append(CuotaDetalleOut(
                numero=i,
                fecha_estimada=fecha,
                valor=valor_cuota,
                estado="PAGADA" if i <= cuotas_pagadas else "PENDIENTE",
            ))
            fecha = fecha + delta

        avance = (cuotas_pagadas / cuotas_totales * 100) if cuotas_totales > 0 else 0

        return EstadoCuentaOut(
            libranza=_libranza_out(row),
            valor_total=valor_total,
            total_pagado=total_pagado,
            saldo_pendiente=saldo_pend,
            cuotas_totales=cuotas_totales,
            cuotas_pagadas=cuotas_pagadas,
            cuotas_pendientes=cuotas_pend,
            porcentaje_avance=round(avance, 2),
            cuotas=cuotas,
        )

    return router


get_session_dependency = _get_session
