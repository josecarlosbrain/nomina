"""M02 — MotorConceptos (orquestador de evaluación)."""
from __future__ import annotations

from decimal import Decimal
from typing import Iterable

from ..domain.arithmetic import round_ceiling_peso
from ..domain.concepto import Concepto
from ..domain.contexto import ContextoEvaluacion
from ..domain.dsl import evaluate
from ..domain.topo import topological_sort


class MotorConceptos:
    """Evalúa una lista de conceptos para un único empleado.

    CRIT-03: el redondeo se aplica solo al RESULTADO FINAL de cada concepto,
    no a los subexpresiones internas. La aritmética intermedia es Decimal exacto.
    """

    def evaluar(
        self,
        conceptos: Iterable[Concepto],
        ctx: ContextoEvaluacion,
    ) -> dict[str, Decimal]:
        ordenados = topological_sort(conceptos)
        env: dict[str, Decimal] = dict(ctx.to_variables())
        resultados: dict[str, Decimal] = {}

        for c in ordenados:
            valor = evaluate(c.formula, env)  # Decimal exacto, sin redondeo intermedio
            if c.rounding_rule == "CEILING_PESO":
                valor = round_ceiling_peso(valor)
            resultados[c.concept_code] = valor
            env[c.concept_code] = valor  # disponible para conceptos dependientes

        return resultados
