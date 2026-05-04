"""M01 — Entidades de dominio: EmpleadoPersona, Cargo, Vinculacion, ParametroNormativo."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from .exceptions import (
    CargoVigenciaInvalidError,
    CedulaInvalidError,
    FechaRetiroInvalidError,
    ParametroOverrideInvalidError,
    TransicionEstadoInvalidError,
)


class TipoDocumento(str, Enum):
    CC = "CC"
    CE = "CE"
    TI = "TI"
    PASAPORTE = "PASAPORTE"
    PEP = "PEP"


class NivelCargo(str, Enum):
    DIRECTIVO = "DIRECTIVO"
    ASESOR = "ASESOR"
    PROFESIONAL = "PROFESIONAL"
    TECNICO = "TECNICO"
    ASISTENCIAL = "ASISTENCIAL"


class RegimenPensional(str, Enum):
    RAIS = "RAIS"
    RPM = "RPM"


class VinculacionEstado(str, Enum):
    BORRADOR = "BORRADOR"
    ACTIVA = "ACTIVA"
    EN_ENCARGO = "EN_ENCARGO"
    SUSPENDIDA = "SUSPENDIDA"
    EN_LICENCIA_NR = "EN_LICENCIA_NR"
    EN_LIQUIDACION = "EN_LIQUIDACION"
    RETIRADA = "RETIRADA"

    def es_activa(self) -> bool:
        return self in {
            VinculacionEstado.ACTIVA,
            VinculacionEstado.EN_ENCARGO,
            VinculacionEstado.SUSPENDIDA,
            VinculacionEstado.EN_LICENCIA_NR,
        }


# ---------------- EmpleadoPersona ----------------

@dataclass
class EmpleadoPersona:
    id: UUID
    cedula: str
    tipo_documento: TipoDocumento
    nombres: str
    apellidos: str
    fecha_nacimiento: date
    genero: str

    @staticmethod
    def validate_cedula(cedula: str, tipo: TipoDocumento) -> None:
        if tipo in (TipoDocumento.CC, TipoDocumento.TI):
            if not (6 <= len(cedula) <= 10):
                raise CedulaInvalidError(f"Cédula {tipo.value} fuera de rango: {cedula}")
            if not cedula.isdigit():
                raise CedulaInvalidError(f"Cédula {tipo.value} debe ser numérica: {cedula}")
        else:
            if not cedula or not cedula.strip():
                raise CedulaInvalidError("Documento vacío")

    @classmethod
    def new(cls, cedula: str, tipo_doc: TipoDocumento, nombres: str, apellidos: str,
            fecha_nacimiento: date, genero: str) -> "EmpleadoPersona":
        cls.validate_cedula(cedula, tipo_doc)
        return cls(
            id=uuid4(), cedula=cedula, tipo_documento=tipo_doc,
            nombres=nombres, apellidos=apellidos,
            fecha_nacimiento=fecha_nacimiento, genero=genero,
        )


# ---------------- Cargo ----------------

@dataclass
class Cargo:
    id: UUID
    tenant_id: UUID
    codigo: str
    denominacion: str
    nivel: NivelCargo
    grado_salarial: str
    asignacion_basica: Decimal
    clase_riesgo_arl: str
    vigencia_desde: date
    vigencia_hasta: Optional[date] = None

    def __post_init__(self):
        if self.asignacion_basica <= Decimal("0"):
            raise CargoVigenciaInvalidError("Asignación básica debe ser positiva")
        # Marca de cierre para inmutabilidad
        object.__setattr__(self, "_locked", self.vigencia_hasta is not None)

    def __setattr__(self, name, value):
        if getattr(self, "_locked", False) and name != "_locked":
            raise CargoVigenciaInvalidError(f"Cargo cerrado es inmutable: campo {name}")
        object.__setattr__(self, name, value)

    def cerrar(self, fecha_hasta: date) -> None:
        # Permitido aun con _locked False (caso normal)
        if self._locked:
            raise CargoVigenciaInvalidError("Cargo ya cerrado")
        if fecha_hasta <= self.vigencia_desde:
            raise CargoVigenciaInvalidError("vigencia_hasta debe ser posterior a vigencia_desde")
        object.__setattr__(self, "vigencia_hasta", fecha_hasta)
        object.__setattr__(self, "_locked", True)

    def validate_ab_against_smlmv(self, smlmv: Decimal) -> None:
        if self.asignacion_basica < smlmv:
            raise CargoVigenciaInvalidError(
                f"Asignación básica {self.asignacion_basica} < SMLMV {smlmv}"
            )

    def vigente_en(self, fecha: date) -> bool:
        return self.vigencia_desde <= fecha and (
            self.vigencia_hasta is None or fecha < self.vigencia_hasta
        )


# ---------------- Vinculacion ----------------

@dataclass
class Vinculacion:
    id: UUID
    tenant_id: UUID
    persona_id: UUID
    cargo_id: UUID
    tipo_nomina_id: UUID
    fecha_ingreso: date
    regimen_pensional: RegimenPensional
    afp_codigo: str
    eps_codigo: str
    cuenta_bancaria: str
    banco_codigo: str
    estado: VinculacionEstado = VinculacionEstado.BORRADOR
    fecha_retiro: Optional[date] = None
    motivo_retiro: Optional[str] = None

    def activate(self) -> None:
        if self.estado != VinculacionEstado.BORRADOR:
            raise TransicionEstadoInvalidError(
                f"No se puede activar desde {self.estado.value}"
            )
        self.estado = VinculacionEstado.ACTIVA

    def retirar(self, fecha_retiro: date, motivo: str) -> None:
        if not self.estado.es_activa():
            raise TransicionEstadoInvalidError(
                f"No se puede retirar desde {self.estado.value}"
            )
        if fecha_retiro < self.fecha_ingreso:
            raise FechaRetiroInvalidError(
                "fecha_retiro no puede ser anterior a fecha_ingreso"
            )
        self.fecha_retiro = fecha_retiro
        self.motivo_retiro = motivo
        self.estado = VinculacionEstado.EN_LIQUIDACION


# ---------------- ParametroNormativo ----------------

@dataclass
class ParametroNormativo:
    id: UUID
    tenant_id: Optional[UUID]
    codigo: str
    valor: Decimal
    vigencia_desde: date
    vigencia_hasta: Optional[date]
    documento_soporte: str

    @classmethod
    def crear_override_tenant(
        cls,
        tenant_id: UUID,
        codigo: str,
        valor: Decimal,
        vigencia_desde: date,
        global_actual: "ParametroNormativo",
    ) -> "ParametroNormativo":
        if global_actual.tenant_id is not None:
            raise ParametroOverrideInvalidError(
                "global_actual debe ser parámetro global (tenant_id=None)"
            )
        if global_actual.codigo != codigo:
            raise ParametroOverrideInvalidError("código no coincide con global")
        if valor < global_actual.valor:
            raise ParametroOverrideInvalidError(
                f"override tenant ({valor}) no puede ser menor al global ({global_actual.valor})"
            )
        return cls(
            id=uuid4(),
            tenant_id=tenant_id,
            codigo=codigo,
            valor=valor,
            vigencia_desde=vigencia_desde,
            vigencia_hasta=None,
            documento_soporte=f"override-tenant:{global_actual.documento_soporte}",
        )
