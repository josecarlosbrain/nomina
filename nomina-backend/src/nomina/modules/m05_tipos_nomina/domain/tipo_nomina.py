"""M05 — TipoNomina, Pensionado, RegimenPensional."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum
import re
from uuid import UUID

from .exceptions import TipoNominaInvalidError


class TipoNominaCodigo(str, Enum):
    EMPLEADO_PUBLICO = "EMPLEADO_PUBLICO"
    TRABAJADOR_OFICIAL = "TRABAJADOR_OFICIAL"
    PENSIONADO = "PENSIONADO"
    APRENDIZ_SENA = "APRENDIZ_SENA"
    SUPERNUMERARIO = "SUPERNUMERARIO"
    PRIMA_JUNIO = "PRIMA_JUNIO"
    PRIMA_DICIEMBRE = "PRIMA_DICIEMBRE"
    CESANTIAS_ANUALES = "CESANTIAS_ANUALES"


class RegimenPensional(str, Enum):
    RPM = "RPM"     # Prima Media con Prestación Definida (Colpensiones)
    RAIS = "RAIS"   # Ahorro Individual con Solidaridad
    REGIMEN_ESPECIAL = "REGIMEN_ESPECIAL"  # magisterio, fuerzas, Ecopetrol


class QuincenaDescuentos(str, Enum):
    PRIMERA = "PRIMERA"
    SEGUNDA = "SEGUNDA"
    AMBAS = "AMBAS"


@dataclass
class TipoNomina:
    id: UUID
    tenant_id: UUID
    codigo: str
    nombre: str
    periodicidad: str  # MENSUAL | QUINCENAL
    quincena_descuentos: str = "SEGUNDA"  # PRIMERA | SEGUNDA | AMBAS

    def __post_init__(self):
        codigo_catalogo = self.codigo in TipoNominaCodigo._value2member_map_
        codigo_sistema = bool(re.fullmatch(r"TN-\d{4}", self.codigo))
        if not (codigo_catalogo or codigo_sistema):
            raise TipoNominaInvalidError(
                f"Código {self.codigo} inválido; usa catálogo MVP o formato TN-0001"
            )
        if self.periodicidad not in ("MENSUAL", "QUINCENAL"):
            raise TipoNominaInvalidError(f"Periodicidad inválida: {self.periodicidad}")
        if self.quincena_descuentos not in ("PRIMERA", "SEGUNDA", "AMBAS"):
            raise TipoNominaInvalidError(f"Quincena descuentos inválida: {self.quincena_descuentos}")


@dataclass
class Pensionado:
    vinculacion_id: UUID
    regimen: RegimenPensional
    fecha_reconocimiento: date
    mesada: Decimal
