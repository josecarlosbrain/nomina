"""M22 — Servicio de Reportes consolidados de nómina.

Genera CSV/JSON para: nómina mensual, histórico empleado, pagos a terceros,
parafiscales, presupuestal, retenciones. Formato CSV es universal y alimenta
Excel/BI externo.
"""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Iterable


@dataclass
class FilaReporte:
    data: dict


class ReportesService:
    def csv(self, columnas: list[str], filas: Iterable[FilaReporte]) -> str:
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=columnas, extrasaction="ignore")
        w.writeheader()
        for f in filas:
            w.writerow({k: str(f.data.get(k, "")) for k in columnas})
        return buf.getvalue()

    # ---- RF-22.1 Nómina mensual ----

    def reporte_nomina_mensual(
        self, periodo: str, liquidaciones: Iterable[dict]
    ) -> str:
        cols = ["empleado_documento", "empleado_nombre", "cargo",
                "total_devengado", "total_deducido", "neto"]
        return self.csv(cols, [FilaReporte(l) for l in liquidaciones])

    # ---- RF-22.2 Histórico empleado ----

    def reporte_historico_empleado(
        self, empleado_doc: str, periodos: Iterable[dict]
    ) -> str:
        cols = ["periodo", "total_devengado", "total_deducido", "neto", "novedades"]
        return self.csv(cols, [FilaReporte(p) for p in periodos])

    # ---- RF-22.3 Pagos a terceros ----

    def reporte_pagos_terceros(self, pagos: Iterable[dict]) -> str:
        cols = ["nit_tercero", "nombre", "concepto", "valor", "periodo"]
        return self.csv(cols, [FilaReporte(p) for p in pagos])

    # ---- RF-22.4 Parafiscales ----

    def reporte_parafiscales(self, aportes: Iterable[dict]) -> str:
        cols = ["operador", "tipo", "ibc", "porcentaje", "valor"]
        return self.csv(cols, [FilaReporte(a) for a in aportes])

    # ---- RF-22.5 Presupuestal ----

    def reporte_presupuestal(self, rubros: Iterable[dict]) -> str:
        cols = ["codigo", "nombre", "apropiacion_vigente", "comprometido",
                "obligado", "pagado", "disponible", "pct_ejecucion"]
        return self.csv(cols, [FilaReporte(r) for r in rubros])

    # ---- RF-22.6 Retenciones ----

    def reporte_retenciones(self, retenciones: Iterable[dict]) -> str:
        cols = ["empleado_documento", "empleado_nombre", "base_gravable",
                "uvt_base", "retencion_mes", "retencion_acumulada"]
        return self.csv(cols, [FilaReporte(r) for r in retenciones])

    # ---- RF-22.7 Indicadores/totales ----

    def totales_periodo(self, liquidaciones: Iterable[dict]) -> dict:
        dev = Decimal("0")
        ded = Decimal("0")
        neto = Decimal("0")
        n = 0
        for l in liquidaciones:
            dev += Decimal(str(l.get("total_devengado", 0)))
            ded += Decimal(str(l.get("total_deducido", 0)))
            neto += Decimal(str(l.get("neto", 0)))
            n += 1
        return {
            "empleados": n,
            "total_devengado": dev,
            "total_deducido": ded,
            "total_neto": neto,
        }
