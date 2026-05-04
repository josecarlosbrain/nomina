"""M12 — DianXmlService (nómina electrónica, Resolución DIAN 000013/2021).

LEGAL-06:
- CUNE = sha256 determinístico sobre (nit, consecutivo, empleado_doc, total, fecha_bogota).
- Fecha de generación en zona America/Bogota (ISO con offset -05:00).
- Numeración consecutiva por tenant/prefijo.

MVP emite un XML simplificado NO oficial (estructura lógica). La integración UBL
real con los esquemas DIAN se completa en una iteración posterior.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from decimal import Decimal

from .definitiva_service import ResumenDefinitiva

BOGOTA_TZ = timezone(timedelta(hours=-5))


@dataclass
class DocumentoNominaElectronica:
    numero: str
    cune: str
    fecha_generacion: str  # ISO 8601 con offset -05:00
    xml: str


class DianXmlService:
    def __init__(self, nit_empleador: str, prefijo: str = "NE") -> None:
        self.nit_empleador = nit_empleador
        self.prefijo = prefijo

    def _fecha_bogota(self) -> str:
        return datetime.now(BOGOTA_TZ).isoformat()

    def _calcular_cune(
        self,
        numero: str,
        empleado_doc: str,
        total: Decimal,
        fecha: str,
    ) -> str:
        base = f"{self.nit_empleador}|{numero}|{empleado_doc}|{total}|{fecha}"
        return hashlib.sha256(base.encode("utf-8")).hexdigest()

    def generar_documento(
        self,
        resumen: ResumenDefinitiva,
        empleado_doc: str,
        consecutivo: int,
    ) -> DocumentoNominaElectronica:
        numero = f"{self.prefijo}{consecutivo}"
        fecha = self._fecha_bogota()
        cune = self._calcular_cune(numero, empleado_doc, resumen.total, fecha)

        xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<NominaIndividual xmlns="dian:gov:co:facturaelectronica:NominaIndividual">
  <Empleador>
    <NIT>{self.nit_empleador}</NIT>
  </Empleador>
  <Trabajador>
    <NumeroDocumento>{empleado_doc}</NumeroDocumento>
  </Trabajador>
  <Numero>{numero}</Numero>
  <CUNE>{cune}</CUNE>
  <FechaGen>{fecha}</FechaGen>
  <Devengados>
    <Cesantias>{resumen.cesantias}</Cesantias>
    <InteresesCesantias>{resumen.intereses_cesantias}</InteresesCesantias>
    <Prima>{resumen.prima_servicios}</Prima>
    <Vacaciones>{resumen.vacaciones}</Vacaciones>
    <IndemnizacionMoratoria>{resumen.indemnizacion_moratoria}</IndemnizacionMoratoria>
  </Devengados>
  <Total>{resumen.total}</Total>
</NominaIndividual>"""

        return DocumentoNominaElectronica(
            numero=numero,
            cune=cune,
            fecha_generacion=fecha,
            xml=xml,
        )
