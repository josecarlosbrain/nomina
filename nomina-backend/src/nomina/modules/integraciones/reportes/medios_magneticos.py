"""Medios Magnéticos DIAN — Formato 2276."""
from __future__ import annotations
import csv
import io
from dataclasses import dataclass
from decimal import Decimal
from typing import Optional
from uuid import UUID


FORMATO_2276_CAMPOS = [
    "concepto", "tipo_documento", "numero_identificacion",
    "primer_apellido", "segundo_apellido", "primer_nombre", "otros_nombres",
    "direccion", "codigo_departamento", "codigo_municipio",
    "pais_residencia", "valor_acumulado_pagos",
]


@dataclass(frozen=True)
class ErrorValidacion2276:
    campo: str
    mensaje: str
    empleado_id: Optional[UUID] = None


def validar_datos_2276(registros: list[dict]) -> list[ErrorValidacion2276]:
    errores = []
    for r in registros:
        if not r.get("numero_identificacion"):
            errores.append(ErrorValidacion2276(campo="numero_identificacion", mensaje="NIT/CC vacío", empleado_id=r.get("id")))
        if not r.get("valor_acumulado_pagos"):
            errores.append(ErrorValidacion2276(campo="valor_acumulado_pagos", mensaje="Valor acumulado vacío", empleado_id=r.get("id")))
    return errores


def generar_formato_2276(registros: list[dict]) -> bytes:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=FORMATO_2276_CAMPOS, extrasaction="ignore", delimiter="|")
    for r in registros:
        writer.writerow(r)
    return buf.getvalue().encode("utf-8")
