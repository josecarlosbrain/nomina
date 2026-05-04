"""Router /prestaciones: liquidación de prima semestral y cesantías anuales."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from ...m02_motor.domain.arithmetic import round_ceiling_peso


class LiquidarPrimaIn(BaseModel):
    anio: int
    semestre: int  # 1 = junio, 2 = diciembre


class LiquidarCesantiasIn(BaseModel):
    anio: int


class PrestacionOut(BaseModel):
    id: UUID
    vinculacion_id: UUID
    tipo: str
    anio: int
    semestre: int | None
    dias_trabajados: int
    salario_base: float
    auxilio_transporte: float
    valor_liquidado: float
    estado: str


class ResumenPrestacionOut(BaseModel):
    tipo: str
    anio: int
    total_empleados: int
    total_liquidado: float
    detalle: list[PrestacionOut]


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
    router = APIRouter(prefix="/prestaciones", tags=["prestaciones sociales"])

    @router.post("/prima", response_model=ResumenPrestacionOut)
    async def liquidar_prima(
        body: LiquidarPrimaIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        """Liquida prima de servicios semestral para todos los empleados activos.
        Prima = (salario + aux_transporte) * dias_trabajados / 360
        """
        from ...m01_maestros.infrastructure.orm_models import VinculacionModel, EmpleadoPersonaModel

        tipo = f"PRIMA_{'JUNIO' if body.semestre == 1 else 'DICIEMBRE'}"

        # Fechas del semestre
        if body.semestre == 1:
            fecha_ini = date(body.anio, 1, 1)
            fecha_fin = date(body.anio, 6, 30)
        else:
            fecha_ini = date(body.anio, 7, 1)
            fecha_fin = date(body.anio, 12, 31)

        # Leer parámetros
        aux_val = Decimal("215000")  # default
        try:
            r = (await session.execute(text(
                "SELECT valor FROM parametro_normativo WHERE codigo = 'AUX_TRANSPORTE' ORDER BY vigencia_desde DESC LIMIT 1"
            ))).first()
            if r:
                aux_val = Decimal(str(r[0]))
        except Exception:
            pass

        smlmv = Decimal("1535000")
        try:
            r = (await session.execute(text(
                "SELECT valor FROM parametro_normativo WHERE codigo = 'SMLMV' ORDER BY vigencia_desde DESC LIMIT 1"
            ))).first()
            if r:
                smlmv = Decimal(str(r[0]))
        except Exception:
            pass

        # Empleados activos
        stmt = (
            select(VinculacionModel, EmpleadoPersonaModel)
            .join(EmpleadoPersonaModel, VinculacionModel.persona_id == EmpleadoPersonaModel.id)
            .where(
                VinculacionModel.tenant_id == tenant_id,
                VinculacionModel.estado.in_(["ACTIVO", "ACTIVA"]),
            )
        )
        rows = (await session.execute(stmt)).all()
        detalle = []

        for vinc, persona in rows:
            salario = vinc.salario_base or Decimal("0")
            # Calcular días trabajados en el semestre
            ingreso = vinc.fecha_ingreso or fecha_ini
            dias_inicio = max(ingreso, fecha_ini)
            dias = (fecha_fin - dias_inicio).days + 1
            dias = max(0, min(dias, 180))

            # Auxilio transporte aplica si salario < 2 SMLMV
            aux = aux_val if salario < smlmv * 2 else Decimal("0")

            # Prima = (salario + aux) * dias / 360
            prima = round_ceiling_peso((salario + aux) * Decimal(dias) / Decimal("360"))

            await session.execute(text("""
                INSERT INTO liquidacion_prestacion (id, tenant_id, vinculacion_id, tipo, anio, semestre,
                    dias_trabajados, salario_base, auxilio_transporte, valor_liquidado, estado)
                VALUES (:id, :tid, :vid, :tipo, :anio, :sem, :dias, :sal, :aux, :val, 'CALCULADO')
                ON CONFLICT (tenant_id, vinculacion_id, tipo, anio, semestre) DO UPDATE
                SET dias_trabajados = :dias, salario_base = :sal, auxilio_transporte = :aux,
                    valor_liquidado = :val, estado = 'CALCULADO'
            """), {
                "id": str(uuid4()), "tid": str(tenant_id), "vid": str(vinc.id),
                "tipo": tipo, "anio": body.anio, "sem": body.semestre,
                "dias": dias, "sal": str(salario), "aux": str(aux), "val": str(prima),
            })

            detalle.append(PrestacionOut(
                id=uuid4(), vinculacion_id=vinc.id, tipo=tipo,
                anio=body.anio, semestre=body.semestre,
                dias_trabajados=dias, salario_base=float(salario),
                auxilio_transporte=float(aux), valor_liquidado=float(prima), estado="CALCULADO",
            ))

        await session.commit()
        total = sum(d.valor_liquidado for d in detalle)
        return ResumenPrestacionOut(
            tipo=tipo, anio=body.anio, total_empleados=len(detalle),
            total_liquidado=total, detalle=detalle,
        )

    @router.post("/cesantias", response_model=ResumenPrestacionOut)
    async def liquidar_cesantias(
        body: LiquidarCesantiasIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        """Liquida cesantías anuales + intereses para consignación en febrero.
        Cesantías = (salario + aux) * dias / 360
        Intereses = cesantías * 12% * dias / 360
        """
        from ...m01_maestros.infrastructure.orm_models import VinculacionModel, EmpleadoPersonaModel

        fecha_ini = date(body.anio, 1, 1)
        fecha_fin = date(body.anio, 12, 31)

        aux_val = Decimal("215000")
        smlmv = Decimal("1535000")
        try:
            r = (await session.execute(text("SELECT valor FROM parametro_normativo WHERE codigo = 'AUX_TRANSPORTE' ORDER BY vigencia_desde DESC LIMIT 1"))).first()
            if r: aux_val = Decimal(str(r[0]))
            r = (await session.execute(text("SELECT valor FROM parametro_normativo WHERE codigo = 'SMLMV' ORDER BY vigencia_desde DESC LIMIT 1"))).first()
            if r: smlmv = Decimal(str(r[0]))
        except Exception:
            pass

        stmt = (
            select(VinculacionModel, EmpleadoPersonaModel)
            .join(EmpleadoPersonaModel, VinculacionModel.persona_id == EmpleadoPersonaModel.id)
            .where(VinculacionModel.tenant_id == tenant_id, VinculacionModel.estado.in_(["ACTIVO", "ACTIVA"]))
        )
        rows = (await session.execute(stmt)).all()
        detalle = []

        for vinc, persona in rows:
            salario = vinc.salario_base or Decimal("0")
            ingreso = vinc.fecha_ingreso or fecha_ini
            dias_inicio = max(ingreso, fecha_ini)
            dias = (fecha_fin - dias_inicio).days + 1
            dias = max(0, min(dias, 360))

            aux = aux_val if salario < smlmv * 2 else Decimal("0")
            cesantias = round_ceiling_peso((salario + aux) * Decimal(dias) / Decimal("360"))
            intereses = round_ceiling_peso(cesantias * Decimal("0.12") * Decimal(dias) / Decimal("360"))

            # Guardar cesantías
            for tipo, valor in [("CESANTIAS_ANUALES", cesantias), ("INTERESES_CESANTIAS", intereses)]:
                await session.execute(text("""
                    INSERT INTO liquidacion_prestacion (id, tenant_id, vinculacion_id, tipo, anio, semestre,
                        dias_trabajados, salario_base, auxilio_transporte, valor_liquidado, estado)
                    VALUES (:id, :tid, :vid, :tipo, :anio, NULL, :dias, :sal, :aux, :val, 'CALCULADO')
                    ON CONFLICT (tenant_id, vinculacion_id, tipo, anio, semestre) DO UPDATE
                    SET dias_trabajados = :dias, salario_base = :sal, auxilio_transporte = :aux,
                        valor_liquidado = :val, estado = 'CALCULADO'
                """), {
                    "id": str(uuid4()), "tid": str(tenant_id), "vid": str(vinc.id),
                    "tipo": tipo, "anio": body.anio, "dias": dias,
                    "sal": str(salario), "aux": str(aux), "val": str(valor),
                })

            detalle.append(PrestacionOut(
                id=uuid4(), vinculacion_id=vinc.id, tipo="CESANTIAS_ANUALES",
                anio=body.anio, semestre=None, dias_trabajados=dias,
                salario_base=float(salario), auxilio_transporte=float(aux),
                valor_liquidado=float(cesantias + intereses), estado="CALCULADO",
            ))

        await session.commit()
        total = sum(d.valor_liquidado for d in detalle)
        return ResumenPrestacionOut(
            tipo="CESANTIAS_ANUALES", anio=body.anio,
            total_empleados=len(detalle), total_liquidado=total, detalle=detalle,
        )

    @router.get("/historial", response_model=list[PrestacionOut])
    async def historial_prestaciones(
        anio: int,
        tipo: str | None = None,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        q = "SELECT id, vinculacion_id, tipo, anio, semestre, dias_trabajados, salario_base, auxilio_transporte, valor_liquidado, estado FROM liquidacion_prestacion WHERE tenant_id = :tid AND anio = :anio"
        params: dict = {"tid": str(tenant_id), "anio": anio}
        if tipo:
            q += " AND tipo = :tipo"
            params["tipo"] = tipo
        q += " ORDER BY tipo, valor_liquidado DESC"
        rows = (await session.execute(text(q), params)).all()
        return [PrestacionOut(
            id=r[0], vinculacion_id=r[1], tipo=r[2], anio=r[3], semestre=r[4],
            dias_trabajados=r[5], salario_base=float(r[6]), auxilio_transporte=float(r[7]),
            valor_liquidado=float(r[8]), estado=r[9],
        ) for r in rows]

    return router


get_session_dependency = _get_session
