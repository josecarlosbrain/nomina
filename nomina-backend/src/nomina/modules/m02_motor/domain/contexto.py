"""M02 — ContextoEvaluacion (in-memory value object)."""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from datetime import date
from decimal import Decimal
from uuid import UUID


@dataclass
class ContextoEvaluacion:
    vinculacion_id: UUID
    periodo_id: UUID
    fecha_corte: date
    AB: Decimal
    dias_laborados: int
    dias_periodo: int
    SMLMV: Decimal
    UVT: Decimal
    AUX_TRANSPORTE: Decimal
    factor_promedio_6m: Decimal
    factor_promedio_12m: Decimal
    horas_extras_diurnas: Decimal
    horas_extras_nocturnas: Decimal
    horas_extras_dominicales_diurnas: Decimal
    horas_extras_dominicales_nocturnas: Decimal
    convencion_valores: dict
    es_salario_integral: bool
    IBC: Decimal = Decimal("0")  # Pre-calculado antes del motor
    RETENCION_CALCULADA: Decimal = Decimal("0")  # Pre-calculado por RetencionService

    def to_variables(self) -> dict[str, Decimal]:
        v: dict[str, Decimal] = {
            "AB": self.AB,
            "dias_laborados": Decimal(self.dias_laborados),
            "dias_periodo": Decimal(self.dias_periodo),
            "SMLMV": self.SMLMV,
            "UVT": self.UVT,
            "AUX_TRANSPORTE": self.AUX_TRANSPORTE,
            "factor_promedio_6m": self.factor_promedio_6m,
            "factor_promedio_12m": self.factor_promedio_12m,
            "horas_extras_diurnas": self.horas_extras_diurnas,
            "horas_extras_nocturnas": self.horas_extras_nocturnas,
            "horas_extras_dominicales_diurnas": self.horas_extras_dominicales_diurnas,
            "horas_extras_dominicales_nocturnas": self.horas_extras_dominicales_nocturnas,
            "es_salario_integral": Decimal(1 if self.es_salario_integral else 0),
            "IBC": self.IBC,
            "RETENCION_CALCULADA": self.RETENCION_CALCULADA,
        }
        for k, val in self.convencion_valores.items():
            v[f"convencion_valor_{k}"] = Decimal(val)
        return v

    def hash(self) -> str:
        payload = {
            "vinculacion_id": str(self.vinculacion_id),
            "periodo_id": str(self.periodo_id),
            "fecha_corte": self.fecha_corte.isoformat(),
            "AB": str(self.AB),
            "dias_laborados": self.dias_laborados,
            "dias_periodo": self.dias_periodo,
            "SMLMV": str(self.SMLMV),
            "UVT": str(self.UVT),
            "AUX_TRANSPORTE": str(self.AUX_TRANSPORTE),
            "f6m": str(self.factor_promedio_6m),
            "f12m": str(self.factor_promedio_12m),
            "hed": str(self.horas_extras_diurnas),
            "hen": str(self.horas_extras_nocturnas),
            "hedd": str(self.horas_extras_dominicales_diurnas),
            "hedn": str(self.horas_extras_dominicales_nocturnas),
            "conv": {k: str(v) for k, v in sorted(self.convencion_valores.items())},
            "integral": self.es_salario_integral,
        }
        return hashlib.sha256(
            json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
