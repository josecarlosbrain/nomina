"""DAFP — Exportador de estructura de planta de personal."""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from typing import Optional
from uuid import UUID

from .sigep import ErrorValidacion


DAFP_CAMPOS = [
    "codigo_dependencia", "nombre_dependencia", "nivel_jerarquico",
    "codigo_cargo", "denominacion_cargo", "grado", "naturaleza_empleo",
    "estado_cargo",  # ocupado/vacante
]


def validar_datos_dafp(cargos: list[dict]) -> list[ErrorValidacion]:
    errores = []
    for c in cargos:
        if not c.get("codigo_dependencia"):
            errores.append(ErrorValidacion(campo="codigo_dependencia", mensaje="Dependencia sin código"))
        if not c.get("denominacion_cargo"):
            errores.append(ErrorValidacion(campo="denominacion_cargo", mensaje="Cargo sin denominación"))
    return errores


def exportar_dafp_csv(cargos: list[dict]) -> bytes:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=DAFP_CAMPOS, extrasaction="ignore")
    writer.writeheader()
    for c in cargos:
        writer.writerow(c)
    return buf.getvalue().encode("utf-8")
