"""M31 — Entidades de dominio para gestión documental."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum


class TipoDocumentoGenerado(str, Enum):
    CERTIFICADO_LABORAL = "CERTIFICADO_LABORAL"
    CARTA_INGRESO = "CARTA_INGRESO"
    CARTA_RETIRO = "CARTA_RETIRO"
    COMPROBANTE_LIQUIDACION = "COMPROBANTE_LIQUIDACION"
    DESPRENDIBLE_NOMINA = "DESPRENDIBLE_NOMINA"


@dataclass
class DatosEmpresa:
    nit: str
    razon_social: str
    direccion: str
    ciudad: str
    telefono: str
    representante_legal: str
    cargo_representante: str


@dataclass
class DatosEmpleado:
    documento: str
    tipo_documento: str
    nombres: str
    apellidos: str
    cargo: str
    dependencia: str
    fecha_ingreso: date
    fecha_retiro: date | None
    salario_base: float
    tipo_contrato: str


class DocumentoGeneradoError(Exception):
    pass
