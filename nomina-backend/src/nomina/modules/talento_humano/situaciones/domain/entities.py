"""Situaciones Administrativas — domain entities.

Extiende el concepto de Encargo (M03) con tipos adicionales:
comisión de servicios, comisión de estudios, licencia ordinaria,
licencia no remunerada, suspensión, permiso.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Optional
from uuid import UUID


class TipoSituacion(str, Enum):
    ENCARGO = "encargo"
    COMISION_SERVICIOS = "comision_servicios"
    COMISION_ESTUDIOS = "comision_estudios"
    LICENCIA_ORDINARIA = "licencia_ordinaria"
    LICENCIA_NO_REMUNERADA = "licencia_no_remunerada"
    SUSPENSION = "suspension"
    PERMISO = "permiso"
    VACACIONES = "vacaciones"  # read-only link to M08


class EstadoSituacion(str, Enum):
    SOLICITADA = "solicitada"
    APROBADA = "aprobada"
    ACTIVA = "activa"
    FINALIZADA = "finalizada"
    CANCELADA = "cancelada"


class ImpactoNomina(str, Enum):
    NINGUNO = "ninguno"               # comision_servicios, permiso
    DEDUCCION_PROPORCIONAL = "proporcional"  # licencia_no_remunerada (dias)
    DEDUCCION_TOTAL = "total"         # suspension (todo el salario por dias)


# Transiciones validas de la state machine
_TRANSICIONES: dict[EstadoSituacion, set[EstadoSituacion]] = {
    EstadoSituacion.SOLICITADA: {EstadoSituacion.APROBADA, EstadoSituacion.CANCELADA},
    EstadoSituacion.APROBADA: {EstadoSituacion.ACTIVA, EstadoSituacion.CANCELADA},
    EstadoSituacion.ACTIVA: {EstadoSituacion.FINALIZADA},
    EstadoSituacion.FINALIZADA: set(),
    EstadoSituacion.CANCELADA: set(),
}

# Impacto en nomina por tipo
_IMPACTO_POR_TIPO: dict[TipoSituacion, ImpactoNomina] = {
    TipoSituacion.ENCARGO: ImpactoNomina.NINGUNO,
    TipoSituacion.COMISION_SERVICIOS: ImpactoNomina.NINGUNO,
    TipoSituacion.COMISION_ESTUDIOS: ImpactoNomina.NINGUNO,
    TipoSituacion.LICENCIA_ORDINARIA: ImpactoNomina.NINGUNO,
    TipoSituacion.LICENCIA_NO_REMUNERADA: ImpactoNomina.DEDUCCION_PROPORCIONAL,
    TipoSituacion.SUSPENSION: ImpactoNomina.DEDUCCION_TOTAL,
    TipoSituacion.PERMISO: ImpactoNomina.NINGUNO,
    TipoSituacion.VACACIONES: ImpactoNomina.NINGUNO,
}

# Duracion maxima en dias por tipo (Decreto 1083/2015). None = sin limite fijo.
_DURACION_MAXIMA: dict[TipoSituacion, Optional[int]] = {
    TipoSituacion.COMISION_SERVICIOS: 365,
    TipoSituacion.COMISION_ESTUDIOS: 730,
    TipoSituacion.LICENCIA_ORDINARIA: 60,
    TipoSituacion.LICENCIA_NO_REMUNERADA: 365,
    TipoSituacion.SUSPENSION: 90,
    TipoSituacion.PERMISO: 3,
}


class TransicionInvalidaError(Exception):
    pass


class DuracionExcedidaError(Exception):
    pass


class SolapamientoError(Exception):
    pass


@dataclass
class SituacionAdministrativa:
    id: UUID
    tenant_id: UUID
    vinculacion_id: UUID
    tipo: TipoSituacion
    fecha_inicio: date
    fecha_fin: Optional[date]
    acto_administrativo: Optional[str]
    motivo: Optional[str]
    decreto_ref: Optional[str]
    estado: EstadoSituacion = EstadoSituacion.SOLICITADA

    def __post_init__(self):
        if self.fecha_fin is not None and self.fecha_fin < self.fecha_inicio:
            raise ValueError(
                f"fecha_fin ({self.fecha_fin}) anterior a fecha_inicio ({self.fecha_inicio})"
            )

    @property
    def dias(self) -> int:
        fin = self.fecha_fin or date.today()
        return (fin - self.fecha_inicio).days + 1

    @property
    def impacto_nomina(self) -> ImpactoNomina:
        return _IMPACTO_POR_TIPO.get(self.tipo, ImpactoNomina.NINGUNO)

    def cambiar_estado(self, nuevo: EstadoSituacion) -> None:
        validos = _TRANSICIONES.get(self.estado, set())
        if nuevo not in validos:
            raise TransicionInvalidaError(
                f"Transición inválida: {self.estado.value} → {nuevo.value}. "
                f"Válidas: {', '.join(e.value for e in validos)}"
            )
        self.estado = nuevo

    def validar_duracion_decreto(self, *, es_sector_publico: bool = True) -> None:
        """Valida duración máxima según Decreto 1083/2015 (sector público)."""
        if not es_sector_publico:
            return
        max_dias = _DURACION_MAXIMA.get(self.tipo)
        if max_dias is not None and self.dias > max_dias:
            raise DuracionExcedidaError(
                f"{self.tipo.value}: duración {self.dias} días excede máximo "
                f"de {max_dias} días (Decreto 1083/2015)"
            )


@dataclass(frozen=True)
class AlertaVencimiento:
    situacion_id: UUID
    vinculacion_id: UUID
    tipo: TipoSituacion
    fecha_fin: date
    dias_restantes: int


@dataclass(frozen=True)
class ImpactoNominaDetalle:
    tipo_impacto: ImpactoNomina
    dias_afectados: int
    situacion_id: UUID
    tipo_situacion: TipoSituacion
