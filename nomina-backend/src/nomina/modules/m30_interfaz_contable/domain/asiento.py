"""M30 -- Dominio de Interfaz Contable (asientos contables de nomina)."""
from __future__ import annotations

import enum
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from uuid import UUID


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------

class NaturalezaCuenta(str, enum.Enum):
    DEBITO = "DEBITO"
    CREDITO = "CREDITO"


class TipoAsiento(str, enum.Enum):
    NOMINA = "NOMINA"
    SEGURIDAD_SOCIAL = "SEGURIDAD_SOCIAL"
    PARAFISCALES = "PARAFISCALES"
    PROVISIONES = "PROVISIONES"


class EstadoAsiento(str, enum.Enum):
    BORRADOR = "BORRADOR"
    APROBADO = "APROBADO"
    CONTABILIZADO = "CONTABILIZADO"


# ---------------------------------------------------------------------------
# Excepciones
# ---------------------------------------------------------------------------

class InterfazContableError(Exception):
    """Error generico del modulo de interfaz contable."""


# ---------------------------------------------------------------------------
# Value Objects / Entidades
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CuentaContable:
    """Cuenta del PUC (Plan Unico de Cuentas) colombiano."""

    codigo: str          # e.g. "510506"
    nombre: str
    naturaleza: NaturalezaCuenta


@dataclass
class LineaAsiento:
    """Linea individual de un asiento contable (partida doble)."""

    cuenta: str          # codigo PUC
    centro_costo: str
    tercero_doc: str     # documento del tercero (cedula empleado)
    concepto: str        # descripcion del concepto
    debito: Decimal = Decimal("0")
    credito: Decimal = Decimal("0")


@dataclass
class AsientoContable:
    """Asiento contable completo (partida doble)."""

    id: UUID
    tenant_id: UUID
    periodo_id: UUID
    tipo: TipoAsiento
    fecha: date
    descripcion: str
    lineas: list[LineaAsiento] = field(default_factory=list)
    estado: EstadoAsiento = EstadoAsiento.BORRADOR

    # ------------------------------------------------------------------
    # Metodos de dominio
    # ------------------------------------------------------------------

    def total_debitos(self) -> Decimal:
        return sum((ln.debito for ln in self.lineas), Decimal("0"))

    def total_creditos(self) -> Decimal:
        return sum((ln.credito for ln in self.lineas), Decimal("0"))

    def esta_cuadrado(self) -> bool:
        """Valida que la suma de debitos == suma de creditos (partida doble)."""
        return self.total_debitos() == self.total_creditos()


# ---------------------------------------------------------------------------
# Mapeo de cuentas PUC para nomina colombiana
# ---------------------------------------------------------------------------

CUENTAS_NOMINA: dict[str, str] = {
    # Gasto nomina (debito)
    "SUELDO": "510506",
    "AUXILIO_TRANSPORTE": "510527",
    "HORAS_EXTRAS": "510515",
    "PRIMA_SERVICIOS": "510530",
    "VACACIONES": "510533",
    "CESANTIAS": "510536",
    "INTERESES_CESANTIAS": "510539",
    # Pasivo aportes SS (credito)
    "SALUD_EMPLEADOR": "237005",
    "PENSION_EMPLEADOR": "237006",
    "ARL": "237010",
    # Pasivo parafiscales (credito)
    "SENA": "237025",
    "ICBF": "237030",
    "CCF": "237035",
    # Pasivo nomina por pagar (credito)
    "NOMINA_POR_PAGAR": "250505",
    # Retencion en la fuente (credito)
    "RETEFUENTE": "236505",
    # Descuento salud/pension empleado (credito)
    "SALUD_EMPLEADO": "237005",
    "PENSION_EMPLEADO": "237006",
    # Provisiones (credito)
    "PROV_CESANTIAS": "261005",
    "PROV_INTERESES": "261010",
    "PROV_PRIMA": "261015",
    "PROV_VACACIONES": "261020",
}

# Mapeo inverso de codigos de concepto del motor a claves PUC
# (los codigos del motor usan nombres ligeramente distintos)
CONCEPTO_A_PUC: dict[str, str] = {
    "SUELDO": "SUELDO",
    "AUX_TRANSPORTE": "AUXILIO_TRANSPORTE",
    "AUXILIO_TRANSPORTE": "AUXILIO_TRANSPORTE",
    "HORAS_EXTRAS_DIURNAS": "HORAS_EXTRAS",
    "HORAS_EXTRAS_NOCTURNAS": "HORAS_EXTRAS",
    "HORAS_EXTRAS_DOM_DIURNAS": "HORAS_EXTRAS",
    "HORAS_EXTRAS_DOM_NOCTURNAS": "HORAS_EXTRAS",
    "PRIMA_SERVICIOS": "PRIMA_SERVICIOS",
    "VACACIONES": "VACACIONES",
    "CESANTIAS": "CESANTIAS",
    "INTERESES_CESANTIAS": "INTERESES_CESANTIAS",
    # Deducciones empleado
    "APORTE_SALUD_EMP": "SALUD_EMPLEADO",
    "APORTE_PENSION_EMP": "PENSION_EMPLEADO",
    "RETEFUENTE": "RETEFUENTE",
}

# Conceptos de gasto (van al debito)
CONCEPTOS_GASTO: set[str] = {
    "SUELDO", "AUX_TRANSPORTE", "AUXILIO_TRANSPORTE",
    "HORAS_EXTRAS_DIURNAS", "HORAS_EXTRAS_NOCTURNAS",
    "HORAS_EXTRAS_DOM_DIURNAS", "HORAS_EXTRAS_DOM_NOCTURNAS",
    "PRIMA_SERVICIOS", "VACACIONES", "CESANTIAS", "INTERESES_CESANTIAS",
}

# Conceptos de deduccion al empleado (van al credito)
CONCEPTOS_DEDUCCION: set[str] = {
    "APORTE_SALUD_EMP", "APORTE_PENSION_EMP", "RETEFUENTE",
}
