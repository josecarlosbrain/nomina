"""M17 — PreNominaService: orquesta evaluación por período.

- BR-M02-09: error en un empleado no aborta el período; se acumula en errores[].
- LEGAL-01 (sentinel period-level): ningún snapshot puede tener IBC > 25×SMLMV.
  Si CRIT-02 (cap en calcular_ibc) se rompió por bug/manipulación, este sentinel
  lanza SentinelIBCViolationError ANTES de persistir/aprobar (defensa en profundidad).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Iterable, Optional
from uuid import UUID

from ...m02_motor.application.engine import MotorConceptos
from ...m02_motor.application.ibc_calculator import CAP_IBC_SMLMV, calcular_ibc
from ...m02_motor.domain.concepto import Concepto, TipoConcepto
from ...m02_motor.domain.contexto import ContextoEvaluacion
from ...m13_pila.application.aportes_service import AportesService
from ..domain.exceptions import PeriodoEstadoInvalidoError
from ..domain.periodo import EstadoPeriodo, Periodo

_DEVENGO_TIPOS = {
    TipoConcepto.DEVENGO_SALARIAL,
    TipoConcepto.DEVENGO_NO_SALARIAL,
    TipoConcepto.HORA_EXTRA,
    TipoConcepto.PRESTACION,
}
_DEDUCCION_TIPOS = {
    TipoConcepto.DEDUCCION_OBLIGATORIA,
    TipoConcepto.DEDUCCION_AUTORIZADA,
    TipoConcepto.EMBARGO,
    TipoConcepto.LIBRANZA,
}
_APORTE_EMPLEADOR_TIPOS = {
    TipoConcepto.APORTE_EMPLEADOR,
}


class SentinelIBCViolationError(RuntimeError):
    """LEGAL-01 period-level: algún snapshot excede el cap IBC = 25×SMLMV."""


@dataclass
class SnapshotEmpleado:
    vinculacion_id: UUID
    conceptos: dict[str, Decimal]
    ibc: Decimal
    total_devengos: Decimal
    total_deducciones: Decimal
    neto: Decimal
    input_hash: Optional[str] = None
    # Aportes del empleado incluidos dentro de total_deducciones (M13)
    conceptos_aportes_empleado: dict[str, Decimal] = field(default_factory=dict)
    # Aportes del empleador (no afectan el neto del empleado; alimentan PILA)
    aportes_empleador: dict[str, Decimal] = field(default_factory=dict)


@dataclass
class ErrorCalculo:
    vinculacion_id: UUID
    concept_code: str
    mensaje: str


@dataclass
class ResultadoPreNomina:
    periodo_id: UUID
    snapshots: list[SnapshotEmpleado] = field(default_factory=list)
    errores: list[ErrorCalculo] = field(default_factory=list)

    def agregar_error(self, vinculacion_id: UUID, concept_code: str, mensaje: str) -> None:
        self.errores.append(ErrorCalculo(vinculacion_id, concept_code, mensaje))

    def puede_cerrar(self) -> bool:
        return len(self.errores) == 0

    def totales_periodo(self) -> dict[str, Decimal]:
        td = sum((s.total_devengos for s in self.snapshots), Decimal("0"))
        ded = sum((s.total_deducciones for s in self.snapshots), Decimal("0"))
        neto = sum((s.neto for s in self.snapshots), Decimal("0"))
        return {
            "total_devengos": td,
            "total_deducciones": ded,
            "neto": neto,
        }


class PreNominaService:
    def __init__(
        self,
        motor: Optional[MotorConceptos] = None,
        aportes_service: Optional[AportesService] = None,
    ) -> None:
        self._motor = motor or MotorConceptos()
        self._aportes = aportes_service  # opcional: si None, no agrega deducciones SS

    def crear_resultado_vacio(self, periodo: Periodo) -> ResultadoPreNomina:
        return ResultadoPreNomina(periodo_id=periodo.id)

    def ejecutar(
        self,
        periodo: Periodo,
        conceptos: list[Concepto],
        contextos: Iterable[ContextoEvaluacion],
    ) -> ResultadoPreNomina:
        resultado = self.crear_resultado_vacio(periodo)
        for ctx in contextos:
            try:
                valores = self._motor.evaluar(conceptos, ctx)
            except Exception as exc:  # BR-M02-09
                code = getattr(exc, "concept_code", None)
                if not code:
                    code = conceptos[0].concept_code if conceptos else "UNKNOWN"
                resultado.agregar_error(ctx.vinculacion_id, code, str(exc))
                continue

            devengos = Decimal("0")
            deducciones = Decimal("0")
            code_to_tipo = {c.concept_code: c.tipo for c in conceptos}
            conc_aportes_emp: dict[str, Decimal] = {}
            aportes_empr: dict[str, Decimal] = {}

            for code, val in valores.items():
                tipo = code_to_tipo.get(code)
                if tipo in _DEVENGO_TIPOS:
                    devengos += val
                elif tipo in _DEDUCCION_TIPOS:
                    deducciones += val
                    # Clasificar aportes del empleado para PILA
                    if code in ("SALUD_EMPLEADO", "salud"):
                        conc_aportes_emp["salud"] = val
                    elif code in ("PENSION_EMPLEADO", "pension"):
                        conc_aportes_emp["pension"] = val
                    elif code in ("FONDO_SOLIDARIDAD", "fondo_solidaridad"):
                        conc_aportes_emp["fondo_solidaridad"] = val
                elif tipo in _APORTE_EMPLEADOR_TIPOS:
                    # No afecta el neto del empleado
                    if code in ("SALUD_EMPLEADOR",):
                        aportes_empr["salud"] = val
                    elif code in ("PENSION_EMPLEADOR",):
                        aportes_empr["pension"] = val
                    elif code in ("ARL",):
                        aportes_empr["arl"] = val
                    elif code in ("SENA",):
                        aportes_empr["sena"] = val
                    elif code in ("ICBF",):
                        aportes_empr["icbf"] = val
                    elif code in ("CCF",):
                        aportes_empr["ccf"] = val
                    else:
                        aportes_empr[code] = val

            ibc = calcular_ibc(ctx)

            # Fallback: si no hay conceptos de SS en la DB, usar AportesService
            if not conc_aportes_emp and self._aportes is not None:
                resumen = self._aportes.calcular_aportes(
                    ibc=ibc, ab=ctx.AB, smlmv=ctx.SMLMV,
                    tarifas_fsp=getattr(self._aportes, "_tarifas_fsp", None),
                )
                conc_aportes_emp = {
                    "salud": resumen.salud_empleado,
                    "pension": resumen.pension_empleado,
                    "fondo_solidaridad": resumen.fondo_solidaridad,
                }
                deducciones += resumen.salud_empleado + resumen.pension_empleado + resumen.fondo_solidaridad
                aportes_empr = {
                    "salud": resumen.salud_empleador,
                    "pension": resumen.pension_empleador,
                    "arl": resumen.arl,
                    "sena": resumen.sena,
                    "icbf": resumen.icbf,
                    "ccf": resumen.ccf,
                }

            resultado.snapshots.append(
                SnapshotEmpleado(
                    vinculacion_id=ctx.vinculacion_id,
                    conceptos=valores,
                    ibc=ibc,
                    total_devengos=devengos,
                    total_deducciones=deducciones,
                    neto=devengos - deducciones,
                    input_hash=ctx.hash(),
                    conceptos_aportes_empleado=conc_aportes_emp,
                    aportes_empleador=aportes_empr,
                )
            )
        return resultado

    # --- LEGAL-01 sentinel period-level ---

    def verificar_sentinel_ibc(
        self, resultado: ResultadoPreNomina, smlmv: Decimal
    ) -> bool:
        cap = Decimal(smlmv) * CAP_IBC_SMLMV
        for s in resultado.snapshots:
            if s.ibc > cap:
                raise SentinelIBCViolationError(
                    f"LEGAL-01: snapshot {s.vinculacion_id} tiene IBC={s.ibc} > "
                    f"cap {CAP_IBC_SMLMV}×SMLMV={cap}"
                )
        return True

    def aprobar_periodo(self, periodo: Periodo, resultado: ResultadoPreNomina) -> None:
        if not resultado.puede_cerrar():
            raise PeriodoEstadoInvalidoError(
                f"Período tiene {len(resultado.errores)} errores; no puede aprobarse"
            )
        periodo.aprobar()
