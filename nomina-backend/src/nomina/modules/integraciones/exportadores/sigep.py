"""SIGEP II — Exportador de datos de empleados."""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from typing import Optional
from uuid import UUID


@dataclass(frozen=True)
class ErrorValidacion:
    campo: str
    mensaje: str
    empleado_id: Optional[UUID] = None


SIGEP_CAMPOS = [
    "tipo_documento", "numero_documento", "primer_apellido", "segundo_apellido",
    "primer_nombre", "segundo_nombre", "fecha_nacimiento", "genero",
    "cargo", "dependencia", "tipo_vinculacion", "fecha_ingreso",
]


def validar_datos_sigep(empleados: list[dict]) -> list[ErrorValidacion]:
    """Valida que los datos requeridos por SIGEP estén completos."""
    errores = []
    for emp in empleados:
        for campo in ["tipo_documento", "numero_documento", "primer_apellido", "primer_nombre"]:
            if not emp.get(campo):
                errores.append(ErrorValidacion(
                    campo=campo,
                    mensaje=f"Campo obligatorio SIGEP vacío: {campo}",
                    empleado_id=emp.get("id"),
                ))
    return errores


def exportar_sigep_csv(empleados: list[dict]) -> bytes:
    """Genera archivo CSV en formato SIGEP II."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=SIGEP_CAMPOS, extrasaction="ignore")
    writer.writeheader()
    for emp in empleados:
        writer.writerow(emp)
    return buf.getvalue().encode("utf-8")
