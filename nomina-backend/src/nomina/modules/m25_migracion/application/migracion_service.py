"""M25 — Servicio de migración de nóminas históricas."""
from __future__ import annotations

import csv
import hashlib
import io
from datetime import date
from decimal import Decimal, InvalidOperation
from uuid import UUID, uuid4

from ..domain.migracion import (
    ErrorFila,
    EstadoMigracion,
    FilaNominaHistorica,
    LoteMigracion,
    MigracionError,
)


CAMPOS_REQUERIDOS = [
    "periodo", "empleado_documento", "empleado_nombre",
    "total_devengado", "total_deducido", "neto", "concepto_json",
]


class MigracionService:
    def cargar_csv(
        self,
        tenant_id: UUID,
        archivo_nombre: str,
        contenido: str,
    ) -> LoteMigracion:
        h = hashlib.sha256(contenido.encode("utf-8")).hexdigest()
        lote = LoteMigracion(
            id=uuid4(), tenant_id=tenant_id,
            archivo_nombre=archivo_nombre, archivo_hash=h,
            fecha_carga=date.today(),
        )
        reader = csv.DictReader(io.StringIO(contenido))
        if reader.fieldnames is None or any(c not in reader.fieldnames for c in CAMPOS_REQUERIDOS):
            raise MigracionError(
                f"CSV sin columnas requeridas {CAMPOS_REQUERIDOS}"
            )
        for i, row in enumerate(reader, start=2):  # 1 es header
            try:
                fila = FilaNominaHistorica(
                    periodo=row["periodo"].strip(),
                    empleado_documento=row["empleado_documento"].strip(),
                    empleado_nombre=row["empleado_nombre"].strip(),
                    total_devengado=Decimal(row["total_devengado"]),
                    total_deducido=Decimal(row["total_deducido"]),
                    neto=Decimal(row["neto"]),
                    concepto_json=row["concepto_json"],
                )
            except (InvalidOperation, KeyError, ValueError) as exc:
                lote.errores.append(ErrorFila(
                    fila_num=i, codigo="PARSE", mensaje=str(exc), datos=row,
                ))
                continue
            lote.filas.append(fila)
        return lote

    def validar(self, lote: LoteMigracion) -> None:
        errores_nuevos: list[ErrorFila] = []
        for idx, f in enumerate(lote.filas, start=2):
            if not f.cuadra():
                errores_nuevos.append(ErrorFila(
                    fila_num=idx, codigo="CUADRE",
                    mensaje=f"neto {f.neto} != dev-ded ({f.total_devengado - f.total_deducido})",
                    datos={"empleado": f.empleado_documento, "periodo": f.periodo},
                ))
            if f.total_devengado < 0 or f.total_deducido < 0:
                errores_nuevos.append(ErrorFila(
                    fila_num=idx, codigo="NEGATIVO",
                    mensaje="valores negativos no permitidos",
                    datos={"empleado": f.empleado_documento},
                ))
            if len(f.periodo) != 7 or f.periodo[4] != "-":
                errores_nuevos.append(ErrorFila(
                    fila_num=idx, codigo="PERIODO",
                    mensaje=f"formato período inválido: {f.periodo}",
                    datos={},
                ))
        lote.errores.extend(errores_nuevos)
        # Validación de duplicados (empleado, período)
        vistos: set[tuple[str, str]] = set()
        for idx, f in enumerate(lote.filas, start=2):
            clave = (f.empleado_documento, f.periodo)
            if clave in vistos:
                lote.errores.append(ErrorFila(
                    fila_num=idx, codigo="DUPLICADO",
                    mensaje=f"duplicado {clave}",
                    datos={},
                ))
            vistos.add(clave)
        lote.estado = EstadoMigracion.VALIDADA if not lote.errores else EstadoMigracion.RECHAZADA

    def aplicar(self, lote: LoteMigracion) -> None:
        if lote.estado != EstadoMigracion.VALIDADA:
            raise MigracionError("solo VALIDADA puede aplicarse")
        lote.estado = EstadoMigracion.APLICADA
