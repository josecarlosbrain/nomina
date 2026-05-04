"""M01 — PersonaService."""
from __future__ import annotations

from datetime import date

from ..domain.entities import EmpleadoPersona, TipoDocumento
from ..domain.exceptions import PersonaDuplicadaError


class PersonaService:
    def __init__(self, repo):
        self.repo = repo

    async def crear(self, *, cedula: str, tipo_doc: TipoDocumento, nombres: str,
                    apellidos: str, fecha_nacimiento: date, genero: str) -> EmpleadoPersona:
        existente = await self.repo.find_by_cedula(cedula)
        if existente is not None:
            raise PersonaDuplicadaError(
                f"Persona con cédula {cedula} ya existe (historial)",
                persona_id=existente.id,
            )
        p = EmpleadoPersona.new(
            cedula=cedula, tipo_doc=tipo_doc, nombres=nombres,
            apellidos=apellidos, fecha_nacimiento=fecha_nacimiento, genero=genero,
        )
        await self.repo.save(p)
        return p
