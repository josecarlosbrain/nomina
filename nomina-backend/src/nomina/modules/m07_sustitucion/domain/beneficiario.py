"""M07 — Beneficiario de sustitución pensional."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Optional
from uuid import UUID


class TipoBeneficiario(str, Enum):
    CONYUGE = "CONYUGE"
    COMPANERO = "COMPANERO_PERMANENTE"
    HIJO = "HIJO"
    PADRE = "PADRE"
    HERMANO_INVALIDO = "HERMANO_INVALIDO"


@dataclass
class Beneficiario:
    id: UUID
    nombre: str
    tipo: TipoBeneficiario
    fecha_nacimiento: date
    convivencia_anios: int = 0
    tiempo_convivencia_dias: int = 0
    estudiando: bool = False
    invalidez: bool = False

    def edad(self, ref: Optional[date] = None) -> int:
        ref = ref or date.today()
        years = ref.year - self.fecha_nacimiento.year
        if (ref.month, ref.day) < (self.fecha_nacimiento.month, self.fecha_nacimiento.day):
            years -= 1
        return years
