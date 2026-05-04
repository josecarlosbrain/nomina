"""M01 — Repositorios async para Cargo y Vinculacion."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.entities import (
    Cargo,
    NivelCargo,
    RegimenPensional,
    Vinculacion,
    VinculacionEstado,
)
from .orm_models import CargoModel, VinculacionModel


def _to_cargo(row: CargoModel) -> Cargo:
    c = Cargo(
        id=row.id,
        tenant_id=row.tenant_id,
        codigo=row.codigo,
        denominacion=row.denominacion,
        nivel=NivelCargo(row.nivel),
        grado_salarial=row.grado_salarial,
        asignacion_basica=Decimal(row.asignacion_basica),
        clase_riesgo_arl=row.clase_riesgo_arl,
        vigencia_desde=row.vigencia_desde,
        vigencia_hasta=row.vigencia_hasta,
    )
    return c


class CargoRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def add(self, cargo: Cargo) -> Cargo:
        row = CargoModel(
            id=cargo.id,
            tenant_id=self._tenant_id,
            codigo=cargo.codigo,
            denominacion=cargo.denominacion,
            nivel=cargo.nivel.value,
            grado_salarial=cargo.grado_salarial,
            asignacion_basica=cargo.asignacion_basica,
            clase_riesgo_arl=cargo.clase_riesgo_arl,
            vigencia_desde=cargo.vigencia_desde,
            vigencia_hasta=cargo.vigencia_hasta,
        )
        self._s.add(row)
        await self._s.flush()
        return cargo

    async def get(self, cargo_id: UUID) -> Optional[Cargo]:
        stmt = select(CargoModel).where(
            CargoModel.id == cargo_id,
            CargoModel.tenant_id == self._tenant_id,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        return _to_cargo(row) if row else None

    async def list_all(self, limit: int = 200) -> list[Cargo]:
        stmt = (
            select(CargoModel)
            .where(CargoModel.tenant_id == self._tenant_id)
            .order_by(CargoModel.codigo)
            .limit(limit)
        )
        res = await self._s.execute(stmt)
        return [_to_cargo(r) for r in res.scalars().all()]


def _to_vinculacion(row: VinculacionModel) -> Vinculacion:
    return Vinculacion(
        id=row.id,
        tenant_id=row.tenant_id,
        persona_id=row.persona_id,
        cargo_id=row.cargo_id,
        tipo_nomina_id=row.tipo_nomina_id,
        fecha_ingreso=row.fecha_ingreso,
        regimen_pensional=RegimenPensional(row.regimen_pensional),
        afp_codigo=row.afp_codigo,
        eps_codigo=row.eps_codigo,
        cuenta_bancaria=row.cuenta_bancaria,
        banco_codigo=row.banco_codigo,
        estado=VinculacionEstado(row.estado),
        fecha_retiro=row.fecha_retiro,
        motivo_retiro=row.motivo_retiro,
    )


_VINC_EXTRA_FIELDS = (
    "tipo_contrato",
    "fecha_fin_contrato",
    "salario_integral",
    "salario_base",
    "arl_codigo",
    "ccf_codigo",
    "fondo_cesantias_codigo",
    "tipo_jornada",
    "horas_semanales",
    "centro_costo",
    "sede",
    "auxilio_transporte_aplica",
    "fecha_antiguedad_reconocida",
    "sindicato_id",
    "jefe_vinculacion_id",
)


def _vinc_to_dict(row: VinculacionModel) -> dict:
    return {
        "id": row.id,
        "persona_id": row.persona_id,
        "cargo_id": row.cargo_id,
        "tipo_nomina_id": row.tipo_nomina_id,
        "fecha_ingreso": row.fecha_ingreso,
        "fecha_retiro": row.fecha_retiro,
        "motivo_retiro": row.motivo_retiro,
        "estado": VinculacionEstado(row.estado),
        "regimen_pensional": RegimenPensional(row.regimen_pensional),
        "afp_codigo": row.afp_codigo,
        "eps_codigo": row.eps_codigo,
        "cuenta_bancaria": row.cuenta_bancaria,
        "banco_codigo": row.banco_codigo,
        "tipo_contrato": row.tipo_contrato,
        "fecha_fin_contrato": row.fecha_fin_contrato,
        "salario_integral": row.salario_integral,
        "salario_base": float(row.salario_base) if row.salario_base is not None else None,
        "arl_codigo": row.arl_codigo,
        "ccf_codigo": row.ccf_codigo,
        "fondo_cesantias_codigo": row.fondo_cesantias_codigo,
        "tipo_jornada": row.tipo_jornada,
        "horas_semanales": row.horas_semanales,
        "centro_costo": row.centro_costo,
        "sede": row.sede,
        "auxilio_transporte_aplica": row.auxilio_transporte_aplica,
        "fecha_antiguedad_reconocida": row.fecha_antiguedad_reconocida,
        "sindicato_id": row.sindicato_id,
        "jefe_vinculacion_id": row.jefe_vinculacion_id,
    }


class VinculacionRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def add(self, v: Vinculacion, extras: Optional[dict] = None) -> dict:
        extras = extras or {}
        row = VinculacionModel(
            id=v.id,
            tenant_id=self._tenant_id,
            persona_id=v.persona_id,
            cargo_id=v.cargo_id,
            tipo_nomina_id=v.tipo_nomina_id,
            fecha_ingreso=v.fecha_ingreso,
            estado=v.estado.value,
            regimen_pensional=v.regimen_pensional.value,
            afp_codigo=v.afp_codigo,
            eps_codigo=v.eps_codigo,
            cuenta_bancaria=v.cuenta_bancaria,
            banco_codigo=v.banco_codigo,
            **{k: extras[k] for k in _VINC_EXTRA_FIELDS if k in extras and extras[k] is not None},
        )
        self._s.add(row)
        await self._s.flush()
        return _vinc_to_dict(row)

    async def get(self, vinc_id: UUID) -> Optional[Vinculacion]:
        stmt = select(VinculacionModel).where(
            VinculacionModel.id == vinc_id,
            VinculacionModel.tenant_id == self._tenant_id,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        return _to_vinculacion(row) if row else None

    async def get_dict(self, vinc_id: UUID) -> Optional[dict]:
        stmt = select(VinculacionModel).where(
            VinculacionModel.id == vinc_id,
            VinculacionModel.tenant_id == self._tenant_id,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        return _vinc_to_dict(row) if row else None

    async def list_by_persona(self, persona_id: UUID) -> list[dict]:
        stmt = (
            select(VinculacionModel)
            .where(
                VinculacionModel.tenant_id == self._tenant_id,
                VinculacionModel.persona_id == persona_id,
            )
            .order_by(VinculacionModel.fecha_ingreso.desc())
        )
        res = await self._s.execute(stmt)
        return [_vinc_to_dict(r) for r in res.scalars().all()]

    async def list_all(self, limit: int = 500) -> list[dict]:
        stmt = (
            select(VinculacionModel)
            .where(VinculacionModel.tenant_id == self._tenant_id)
            .order_by(VinculacionModel.fecha_ingreso.desc())
            .limit(limit)
        )
        res = await self._s.execute(stmt)
        return [_vinc_to_dict(r) for r in res.scalars().all()]

    async def update_estado(self, v: Vinculacion) -> None:
        row = await self._s.get(VinculacionModel, v.id)
        if row is None:
            return
        row.estado = v.estado.value
        row.fecha_retiro = v.fecha_retiro
        row.motivo_retiro = v.motivo_retiro
        await self._s.flush()

    _EDITABLE_FIELDS = (
        "cargo_id",
        "tipo_nomina_id",
        "regimen_pensional",
        "afp_codigo",
        "eps_codigo",
        "cuenta_bancaria",
        "banco_codigo",
        "tipo_contrato",
        "fecha_fin_contrato",
        "salario_integral",
        "salario_base",
        "arl_codigo",
        "ccf_codigo",
        "fondo_cesantias_codigo",
        "tipo_jornada",
        "horas_semanales",
        "centro_costo",
        "sede",
        "auxilio_transporte_aplica",
        "fecha_antiguedad_reconocida",
        "sindicato_id",
        "jefe_vinculacion_id",
    )

    async def update_fields(self, vinc_id: UUID, data: dict) -> Optional[dict]:
        row = await self._s.get(VinculacionModel, vinc_id)
        if row is None or row.tenant_id != self._tenant_id:
            return None
        for k in self._EDITABLE_FIELDS:
            if k in data:
                value = data[k]
                if k == "regimen_pensional" and value is not None:
                    value = value.value if hasattr(value, "value") else value
                setattr(row, k, value)
        await self._s.flush()
        return _vinc_to_dict(row)
