"""M28 — Servicio F220: consolida año gravable desde nóminas y genera PDF/XML."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Iterable
from uuid import UUID, uuid4

from ..domain.certificado import (
    Certificado220,
    Certificado220Error,
    Empleador220,
    Trabajador220,
)


@dataclass
class LineaPagoAnual:
    concepto: str  # salario|honorario|prestacion|pension|cesantia_interes|viatico|gasto_rep|comision|servicio|otro
    monto: Decimal
    exento: bool = False


@dataclass
class AportesAnuales:
    salud_obligatoria: Decimal
    pension_obligatoria: Decimal
    afc_voluntario: Decimal = Decimal("0")
    pension_voluntaria: Decimal = Decimal("0")


class Certificado220Service:
    def consolidar(
        self,
        tenant_id: UUID,
        anio_gravable: int,
        empleador: Empleador220,
        trabajador: Trabajador220,
        pagos: Iterable[LineaPagoAnual],
        aportes: AportesAnuales,
        retencion_practicada: Decimal,
        fecha_expedicion: date,
    ) -> Certificado220:
        cert = Certificado220(
            id=uuid4(),
            tenant_id=tenant_id,
            anio_gravable=anio_gravable,
            empleador=empleador,
            trabajador=trabajador,
            fecha_expedicion=fecha_expedicion,
        )
        mapa = {
            "salario": "pagos_salarios",
            "honorario": "pagos_honorarios",
            "servicio": "pagos_servicios",
            "comision": "pagos_comisiones",
            "prestacion": "pagos_prestaciones_sociales",
            "viatico": "pagos_viaticos",
            "gasto_rep": "pagos_gastos_representacion",
            "pension": "pagos_pensiones",
            "otro": "otros_pagos",
            "cesantia_interes": "cesantias_intereses_pagados",
        }
        for p in pagos:
            campo = mapa.get(p.concepto)
            if campo is None:
                raise Certificado220Error(f"concepto desconocido: {p.concepto}")
            setattr(cert, campo, getattr(cert, campo) + p.monto)
        cert.aportes_obligatorios_salud = aportes.salud_obligatoria
        cert.aportes_obligatorios_pension = aportes.pension_obligatoria
        cert.aportes_voluntarios_afc = aportes.afc_voluntario
        cert.aportes_voluntarios_pension = aportes.pension_voluntaria
        cert.valor_retencion_practicada = retencion_practicada
        return cert

    def serializar_texto(self, cert: Certificado220) -> str:
        """Representación texto plano del F220 para PDF/preview."""
        e, t = cert.empleador, cert.trabajador
        return (
            f"FORMULARIO 220 — AÑO GRAVABLE {cert.anio_gravable}\n"
            f"EMPLEADOR: {e.razon_social} NIT {e.nit}-{e.dv}\n"
            f"TRABAJADOR: {t.nombre} {t.tipo_documento} {t.documento}\n"
            f"37 Salarios: {cert.pagos_salarios}\n"
            f"38 Honorarios: {cert.pagos_honorarios}\n"
            f"39 Servicios: {cert.pagos_servicios}\n"
            f"40 Comisiones: {cert.pagos_comisiones}\n"
            f"41 Prestaciones sociales: {cert.pagos_prestaciones_sociales}\n"
            f"44 Pensiones: {cert.pagos_pensiones}\n"
            f"46 Cesantías e intereses: {cert.cesantias_intereses_pagados}\n"
            f"TOTAL INGRESOS BRUTOS: {cert.total_ingresos_brutos()}\n"
            f"51 Aportes salud: {cert.aportes_obligatorios_salud}\n"
            f"52 Aportes pensión: {cert.aportes_obligatorios_pension}\n"
            f"87 Retención practicada: {cert.valor_retencion_practicada}\n"
            f"Expedido: {cert.fecha_expedicion}\n"
        )
