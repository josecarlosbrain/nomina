"""M17 — Persistencia de SnapshotEmpleado en M02.liquidacion_empleado + detalle_liquidacion."""
from __future__ import annotations

from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from ...m02_motor.infrastructure.orm_models import (
    DetalleLiquidacionModel,
    LiquidacionEmpleadoModel,
)
from ..application.prenomina_service import ResultadoPreNomina, SnapshotEmpleado


class SnapshotRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def borrar_previos(self, periodo_id: UUID) -> int:
        """Elimina snapshots previos del período (no toca APROBADO/CERRADO).
        Detalles se borran en cascada (ON DELETE CASCADE).
        """
        conn = await self._s.connection()
        result = await conn.execute(
            text(
                "DELETE FROM liquidacion_empleado "
                "WHERE tenant_id = :tid AND periodo_id = :pid "
                "AND estado NOT IN ('APROBADO', 'CERRADO')"
            ),
            {"tid": str(self._tenant_id), "pid": str(periodo_id)},
        )
        self._s.expire_all()
        return result.rowcount

    async def persistir(
        self,
        *,
        resultado: ResultadoPreNomina,
        ejecutado_por: UUID,
        estado: str = "PRE_NOMINA",
    ) -> int:
        """Persiste todos los snapshots + detalle normalizado."""
        # Fase 1: crear todas las liquidaciones (batch)
        liq_ids: list[tuple[UUID, SnapshotEmpleado]] = []
        n = 0
        for snap in resultado.snapshots:
            liq_id = uuid4()
            row = LiquidacionEmpleadoModel(
                id=liq_id,
                tenant_id=self._tenant_id,
                periodo_id=resultado.periodo_id,
                vinculacion_id=snap.vinculacion_id,
                snapshot_version=1,
                estado=estado,
                conceptos_calculados=_serializar_conceptos(snap),
                total_devengos=snap.total_devengos,
                total_deducciones=snap.total_deducciones,
                neto=snap.neto,
                input_hash=snap.input_hash or "",
                ejecutado_por=ejecutado_por,
            )
            self._s.add(row)
            liq_ids.append((liq_id, snap))
            n += 1
        await self._s.flush()  # UN solo flush para todas las liquidaciones

        # Fase 2: crear todos los detalles (batch)
        for liq_id, snap in liq_ids:
            _persistir_detalle(
                self._s,
                tenant_id=self._tenant_id,
                periodo_id=resultado.periodo_id,
                vinculacion_id=snap.vinculacion_id,
                liquidacion_id=liq_id,
                snap=snap,
                estado=estado,
            )
            n += 1
        await self._s.flush()
        return n

    async def marcar_estado(self, periodo_id: UUID, nuevo_estado: str) -> int:
        """Actualiza el estado de todas las liquidaciones y detalles de un periodo."""
        conn = await self._s.connection()
        r1 = await conn.execute(
            text(
                "UPDATE liquidacion_empleado SET estado = :est "
                "WHERE tenant_id = :tid AND periodo_id = :pid"
            ),
            {"est": nuevo_estado, "tid": str(self._tenant_id), "pid": str(periodo_id)},
        )
        await conn.execute(
            text(
                "UPDATE detalle_liquidacion SET estado = :est "
                "WHERE tenant_id = :tid AND periodo_id = :pid"
            ),
            {"est": nuevo_estado, "tid": str(self._tenant_id), "pid": str(periodo_id)},
        )
        self._s.expire_all()
        return r1.rowcount


def _persistir_detalle(
    session: AsyncSession,
    *,
    tenant_id: UUID,
    periodo_id: UUID,
    vinculacion_id: UUID,
    liquidacion_id: UUID,
    snap: SnapshotEmpleado,
    estado: str,
) -> None:
    """Crea filas en detalle_liquidacion a partir del snapshot."""

    # Conceptos regulares (devengos y deducciones)
    for code, val in snap.conceptos.items():
        tipo = "DEDUCCION" if val < 0 else "DEVENGO"
        session.add(DetalleLiquidacionModel(
            id=uuid4(),
            tenant_id=tenant_id,
            periodo_id=periodo_id,
            vinculacion_id=vinculacion_id,
            liquidacion_id=liquidacion_id,
            codigo_concepto=code,
            nombre_concepto=code,
            tipo=tipo,
            valor=abs(val),
            estado=estado,
        ))

    # Aportes del empleado (deducciones)
    for code, val in snap.conceptos_aportes_empleado.items():
        session.add(DetalleLiquidacionModel(
            id=uuid4(),
            tenant_id=tenant_id,
            periodo_id=periodo_id,
            vinculacion_id=vinculacion_id,
            liquidacion_id=liquidacion_id,
            codigo_concepto=f"aporte_empleado:{code}",
            nombre_concepto=code,
            tipo="DEDUCCION",
            valor=abs(val),
            estado=estado,
        ))

    # Aportes del empleador
    for code, val in snap.aportes_empleador.items():
        session.add(DetalleLiquidacionModel(
            id=uuid4(),
            tenant_id=tenant_id,
            periodo_id=periodo_id,
            vinculacion_id=vinculacion_id,
            liquidacion_id=liquidacion_id,
            codigo_concepto=f"aporte_empleador:{code}",
            nombre_concepto=code,
            tipo="APORTE_EMPLEADOR",
            valor=abs(val),
            estado=estado,
        ))


def _serializar_conceptos(snap: SnapshotEmpleado) -> list[dict]:
    def _enc(v):
        if isinstance(v, Decimal):
            return str(v)
        return v

    out: list[dict] = []
    for code, val in snap.conceptos.items():
        out.append({"code": code, "valor": _enc(val), "rol": "concepto"})
    for code, val in snap.conceptos_aportes_empleado.items():
        out.append({"code": f"aporte_empleado:{code}", "valor": _enc(val), "rol": "aporte_emp"})
    for code, val in snap.aportes_empleador.items():
        out.append({"code": f"aporte_empleador:{code}", "valor": _enc(val), "rol": "aporte_empr"})
    out.append({"code": "_ibc", "valor": _enc(snap.ibc), "rol": "meta"})
    return out
