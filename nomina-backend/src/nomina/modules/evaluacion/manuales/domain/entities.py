"""Manuales de Funciones — domain entities."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID


class NivelDominioRequerido(str, Enum):
    BASICO = "basico"
    INTERMEDIO = "intermedio"
    AVANZADO = "avanzado"
    EXPERTO = "experto"


class TipoExperienciaReq(str, Enum):
    PUBLICA = "publica"
    PRIVADA = "privada"
    CUALQUIERA = "cualquiera"


@dataclass
class FuncionCargo:
    id: UUID
    manual_id: UUID
    descripcion: str
    orden: int


@dataclass
class CompetenciaCargo:
    id: UUID
    manual_id: UUID
    competencia_id: UUID  # FK a catalogo competencia (G1S4)
    nivel_dominio: NivelDominioRequerido


@dataclass
class Equivalencia:
    id: UUID
    manual_id: UUID
    descripcion: str  # "24 meses experiencia pública equivale a nivel Tecnólogo"
    meses_experiencia: int
    tipo_experiencia: TipoExperienciaReq
    nivel_educativo_equivalente_id: UUID  # FK a nivel_educativo


@dataclass
class RequisitoCargo:
    id: UUID
    manual_id: UUID
    nivel_educativo_minimo_id: UUID  # FK a nivel_educativo
    areas_conocimiento: list[str]
    experiencia_minima_meses: int
    tipo_experiencia: TipoExperienciaReq
    equivalencias: list[Equivalencia] = field(default_factory=list)


@dataclass
class ActoAdministrativo:
    tipo: str  # "resolucion", "decreto"
    numero: str
    fecha: date


@dataclass
class ManualFunciones:
    id: UUID
    tenant_id: UUID
    cargo_id: UUID
    version: int
    proposito: str
    funciones_esenciales: list[FuncionCargo] = field(default_factory=list)
    contribuciones: Optional[str] = None
    conocimientos_basicos: Optional[str] = None
    conocimientos_esenciales: Optional[str] = None
    competencias: list[CompetenciaCargo] = field(default_factory=list)
    requisito: Optional[RequisitoCargo] = None
    # Nomenclatura Decreto 785/2005
    codigo_dafp: Optional[str] = None
    denominacion_dafp: Optional[str] = None
    grado: Optional[str] = None
    nivel_jerarquico: Optional[str] = None
    # Versionamiento
    acto_administrativo: Optional[ActoAdministrativo] = None
    vigencia_desde: Optional[date] = None
    es_borrador: bool = True

    def publicar(self, *, es_sector_publico: bool, acto: Optional[ActoAdministrativo] = None) -> None:
        if es_sector_publico and acto is None:
            raise ValueError("Sector público requiere acto administrativo para publicar")
        self.acto_administrativo = acto
        self.vigencia_desde = date.today()
        self.es_borrador = False


@dataclass(frozen=True)
class DiffManual:
    """Resultado de comparar dos versiones de un manual."""
    version_a: int
    version_b: int
    campos_modificados: list[CampoModificado]


@dataclass(frozen=True)
class CampoModificado:
    campo: str
    valor_anterior: str
    valor_nuevo: str


def comparar_manuales(a: ManualFunciones, b: ManualFunciones) -> DiffManual:
    """Compara dos versiones de manual y retorna diferencias."""
    cambios = []
    for campo in ("proposito", "contribuciones", "conocimientos_basicos", "conocimientos_esenciales",
                   "codigo_dafp", "denominacion_dafp", "grado", "nivel_jerarquico"):
        va = getattr(a, campo) or ""
        vb = getattr(b, campo) or ""
        if va != vb:
            cambios.append(CampoModificado(campo=campo, valor_anterior=str(va), valor_nuevo=str(vb)))

    fa = len(a.funciones_esenciales)
    fb = len(b.funciones_esenciales)
    if fa != fb:
        cambios.append(CampoModificado(campo="funciones_esenciales", valor_anterior=f"{fa} funciones", valor_nuevo=f"{fb} funciones"))

    ca = len(a.competencias)
    cb = len(b.competencias)
    if ca != cb:
        cambios.append(CampoModificado(campo="competencias", valor_anterior=f"{ca} competencias", valor_nuevo=f"{cb} competencias"))

    return DiffManual(version_a=a.version, version_b=b.version, campos_modificados=cambios)
