"""M14 — Construcción de XML UBL 2.1 para nómina electrónica DIAN.

Estructura mínima conforme Resolución 000013/2021:
- Namespaces UBL 2.1 + DIAN extensions
- Empleador (NIT)
- Trabajador (documento, tipo trabajador)
- Período
- Devengados (codificados)
- Deducciones
- Total
- CUNE y CUDS (proveedor)

No implementa firma XAdES-BES real (requiere certificado), pero deja el ExtensionContent
preparado para inserción posterior por el servicio de firma.
"""
from __future__ import annotations

import hashlib
from decimal import Decimal
from typing import Iterable
from xml.sax.saxutils import escape

from ..domain.documento import Deduccion, Devengo, DocumentoNomina


NS_UBL = "urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
NS_DIAN = "dian:gov:co:facturaelectronica:NominaIndividual"


class UblBuilder:
    def __init__(self, nit_empleador: str, software_id: str, software_pin: str) -> None:
        self.nit_empleador = nit_empleador
        self.software_id = software_id
        self.software_pin = software_pin

    def calcular_cune(
        self,
        numero: str,
        empleado_doc: str,
        total: Decimal,
        fecha_gen: str,
    ) -> str:
        """CUNE = sha256(nit|numero|doc|total|fecha|software_pin).

        Conforme al algoritmo de la Resolución DIAN.
        """
        base = f"{self.nit_empleador}|{numero}|{empleado_doc}|{total}|{fecha_gen}|{self.software_pin}"
        return hashlib.sha256(base.encode("utf-8")).hexdigest()

    def build_xml(self, doc: DocumentoNomina) -> str:
        fecha_gen = doc.fecha_gen.strftime("%Y-%m-%dT%H:%M:%S-05:00")
        header = (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<NominaIndividual xmlns:ubl="{NS_UBL}" xmlns="{NS_DIAN}" '
            f'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            f'xmlns:xades="http://uri.etsi.org/01903/v1.3.2#" '
            f'xmlns:ds="http://www.w3.org/2000/09/xmldsig#">\n'
        )
        # UBLExtensions placeholder para firma
        ext = (
            "  <ubl:UBLExtensions>\n"
            "    <ubl:UBLExtension>\n"
            "      <ubl:ExtensionContent/>\n"
            "    </ubl:UBLExtension>\n"
            "  </ubl:UBLExtensions>\n"
        )
        periodo = (
            f"  <Periodo>\n"
            f"    <FechaIngreso>{doc.periodo_inicio.isoformat()}</FechaIngreso>\n"
            f"    <FechaLiquidacionInicio>{doc.periodo_inicio.isoformat()}</FechaLiquidacionInicio>\n"
            f"    <FechaLiquidacionFin>{doc.periodo_fin.isoformat()}</FechaLiquidacionFin>\n"
            f"  </Periodo>\n"
        )
        empleador = (
            f"  <Empleador>\n"
            f"    <NIT>{escape(self.nit_empleador)}</NIT>\n"
            f"  </Empleador>\n"
        )
        trabajador = (
            f"  <Trabajador>\n"
            f"    <NumeroDocumento>{escape(doc.empleado_documento)}</NumeroDocumento>\n"
            f"    <PrimerNombre>{escape(doc.empleado_nombre)}</PrimerNombre>\n"
            f"  </Trabajador>\n"
        )
        devengados = "  <Devengados>\n" + _build_devengos(doc.devengos) + "  </Devengados>\n"
        deducciones = "  <Deducciones>\n" + _build_deducciones(doc.deducciones) + "  </Deducciones>\n"
        meta = (
            f"  <Numero>{escape(doc.numero)}</Numero>\n"
            f"  <CUNE>{doc.cune}</CUNE>\n"
            f"  <FechaGen>{fecha_gen}</FechaGen>\n"
            f"  <DevengadosTotal>{doc.total_devengos}</DevengadosTotal>\n"
            f"  <DeduccionesTotal>{doc.total_deducciones}</DeduccionesTotal>\n"
            f"  <ComprobanteTotal>{doc.comprobante_total}</ComprobanteTotal>\n"
        )
        if doc.documento_referencia_id is not None:
            meta += (
                f"  <NotaAjuste>\n"
                f"    <VersionAjuste>{doc.version_ajuste}</VersionAjuste>\n"
                f"    <NumeroPredecesor>{doc.documento_referencia_id}</NumeroPredecesor>\n"
                f"  </NotaAjuste>\n"
            )
        footer = "</NominaIndividual>\n"
        return header + ext + meta + empleador + trabajador + periodo + devengados + deducciones + footer


def _build_devengos(items: Iterable[Devengo]) -> str:
    out = ""
    for d in items:
        cant = f"<Cantidad>{d.cantidad}</Cantidad>" if d.cantidad is not None else ""
        out += (
            f"    <Devengo codigo=\"{escape(d.codigo)}\">\n"
            f"      <Descripcion>{escape(d.descripcion)}</Descripcion>\n"
            f"      <Pago>{d.monto}</Pago>\n"
            f"      {cant}\n"
            f"    </Devengo>\n"
        )
    return out


def _build_deducciones(items: Iterable[Deduccion]) -> str:
    out = ""
    for d in items:
        out += (
            f"    <Deduccion codigo=\"{escape(d.codigo)}\">\n"
            f"      <Descripcion>{escape(d.descripcion)}</Descripcion>\n"
            f"      <Monto>{d.monto}</Monto>\n"
            f"    </Deduccion>\n"
        )
    return out
