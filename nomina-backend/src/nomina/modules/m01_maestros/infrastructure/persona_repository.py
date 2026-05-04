"""M01 — SQLAlchemy async repository para EmpleadoPersona.

Soporta los campos extendidos del 0017 (contacto, demografía, foto).
"""
from __future__ import annotations

from typing import Any, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.entities import EmpleadoPersona, TipoDocumento
from .orm_models import EmpleadoPersonaModel


_EXTRA_FIELDS = (
    "email",
    "telefono",
    "direccion",
    "ciudad_residencia",
    "estado_civil",
    "nivel_educativo",
    "profesion",
    "discapacidad",
    "foto_url",
)


def _row_to_dict(row: EmpleadoPersonaModel) -> dict[str, Any]:
    return {
        "id": row.id,
        "cedula": row.cedula,
        "tipo_documento": TipoDocumento(row.tipo_documento),
        "nombres": row.nombres,
        "apellidos": row.apellidos,
        "fecha_nacimiento": row.fecha_nacimiento,
        "genero": row.genero,
        "email": row.email,
        "telefono": row.telefono,
        "direccion": row.direccion,
        "ciudad_residencia": row.ciudad_residencia,
        "estado_civil": row.estado_civil,
        "nivel_educativo": row.nivel_educativo,
        "profesion": row.profesion,
        "discapacidad": row.discapacidad,
        "foto_url": row.foto_url,
    }


def _to_domain(row: EmpleadoPersonaModel) -> EmpleadoPersona:
    return EmpleadoPersona(
        id=row.id,
        cedula=row.cedula,
        tipo_documento=TipoDocumento(row.tipo_documento),
        nombres=row.nombres,
        apellidos=row.apellidos,
        fecha_nacimiento=row.fecha_nacimiento,
        genero=row.genero,
    )


class PersonaRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def add(
        self,
        persona: EmpleadoPersona,
        extras: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        extras = extras or {}
        row = EmpleadoPersonaModel(
            id=persona.id,
            tenant_id=self._tenant_id,
            cedula=persona.cedula,
            tipo_documento=persona.tipo_documento.value,
            nombres=persona.nombres,
            apellidos=persona.apellidos,
            fecha_nacimiento=persona.fecha_nacimiento,
            genero=persona.genero,
            **{k: extras.get(k) for k in _EXTRA_FIELDS if k in extras},
        )
        self._s.add(row)
        await self._s.flush()
        return _row_to_dict(row)

    async def update_extras(
        self, persona_id: UUID, extras: dict[str, Any]
    ) -> Optional[dict[str, Any]]:
        row = await self._s.get(EmpleadoPersonaModel, persona_id)
        if row is None or row.tenant_id != self._tenant_id:
            return None
        for k in _EXTRA_FIELDS:
            if k in extras:
                setattr(row, k, extras[k])
        # También permitir editar campos básicos
        for k in ("nombres", "apellidos", "fecha_nacimiento", "genero"):
            if k in extras and extras[k] is not None:
                setattr(row, k, extras[k])
        await self._s.flush()
        return _row_to_dict(row)

    async def get(self, persona_id: UUID) -> Optional[dict[str, Any]]:
        stmt = select(EmpleadoPersonaModel).where(
            EmpleadoPersonaModel.id == persona_id,
            EmpleadoPersonaModel.tenant_id == self._tenant_id,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        return _row_to_dict(row) if row else None

    async def get_domain(self, persona_id: UUID) -> Optional[EmpleadoPersona]:
        stmt = select(EmpleadoPersonaModel).where(
            EmpleadoPersonaModel.id == persona_id,
            EmpleadoPersonaModel.tenant_id == self._tenant_id,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        return _to_domain(row) if row else None

    async def get_by_cedula(self, cedula: str) -> Optional[EmpleadoPersona]:
        stmt = select(EmpleadoPersonaModel).where(
            EmpleadoPersonaModel.cedula == cedula,
            EmpleadoPersonaModel.tenant_id == self._tenant_id,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        return _to_domain(row) if row else None

    async def list_all(self, limit: int = 100, offset: int = 0) -> list[dict[str, Any]]:
        stmt = (
            select(EmpleadoPersonaModel)
            .where(EmpleadoPersonaModel.tenant_id == self._tenant_id)
            .order_by(EmpleadoPersonaModel.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        res = await self._s.execute(stmt)
        return [_row_to_dict(r) for r in res.scalars().all()]
