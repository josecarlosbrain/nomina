"""M26 — Generación de archivos de dispersión y pagos a terceros."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Iterable
from uuid import UUID, uuid4

from ..domain.dispersion import (
    ArchivoDispersion,
    DispersionInvalidaError,
    FormatoBanco,
    LineaDispersion,
    TipoCuenta,
)


@dataclass
class EmpleadoPago:
    documento: str
    nombre: str
    banco_destino: str
    tipo_cuenta: TipoCuenta
    numero_cuenta: str
    neto: Decimal


@dataclass
class PagoTercero:
    nit: str
    nombre: str
    cuenta_bancaria: str
    banco_codigo: str
    monto: Decimal
    concepto: str
    referencia: str


@dataclass
class ReportePagosPendientes:
    empleados_sin_cuenta: list[str]
    empleados_sin_banco: list[str]


class DispersionService:
    def generar_archivo_empleados(
        self,
        tenant_id: UUID,
        periodo_id: UUID,
        empleados: Iterable[EmpleadoPago],
        formato: FormatoBanco,
        banco_pagador: str,
        fecha_pago: date,
        numero_nomina: str,
    ) -> tuple[ArchivoDispersion, ReportePagosPendientes]:
        lineas: list[LineaDispersion] = []
        sin_cuenta: list[str] = []
        sin_banco: list[str] = []

        for e in empleados:
            if not e.numero_cuenta:
                sin_cuenta.append(e.documento)
                continue
            if not e.banco_destino:
                sin_banco.append(e.documento)
                continue
            if e.neto <= Decimal("0"):
                continue  # RF-26.2: excluir ceros/negativos
            lineas.append(
                LineaDispersion(
                    empleado_documento=e.documento,
                    empleado_nombre=e.nombre,
                    tipo_cuenta=e.tipo_cuenta,
                    numero_cuenta=e.numero_cuenta,
                    banco_destino_codigo=e.banco_destino,
                    valor=e.neto,
                    referencia=numero_nomina,
                )
            )

        arch = ArchivoDispersion(
            id=uuid4(),
            tenant_id=tenant_id,
            periodo_id=periodo_id,
            formato=formato,
            banco_pagador_codigo=banco_pagador,
            lineas=lineas,
            fecha_pago=fecha_pago,
        )
        reporte = ReportePagosPendientes(
            empleados_sin_cuenta=sin_cuenta, empleados_sin_banco=sin_banco
        )
        return arch, reporte

    def serializar_txt_ancho_fijo(self, arch: ArchivoDispersion) -> str:
        """RF-26.2: layout TXT ancho fijo genérico ACH.

        Campos: cedula(15), nombre(40), tipo_cuenta(1), cuenta(20),
        banco(3), valor(15), ref(20) = 114 chars por línea.
        """
        out: list[str] = []
        for l in arch.lineas:
            ced = l.empleado_documento.ljust(15)[:15]
            nom = l.empleado_nombre.ljust(40)[:40]
            tc = "A" if l.tipo_cuenta == TipoCuenta.AHORROS else "C"
            cta = l.numero_cuenta.ljust(20)[:20]
            bco = l.banco_destino_codigo.rjust(3, "0")[:3]
            val = str(int(l.valor)).rjust(15, "0")
            ref = l.referencia.ljust(20)[:20]
            out.append(f"{ced}{nom}{tc}{cta}{bco}{val}{ref}")
        return "\n".join(out) + "\n"

    def serializar_pain001(self, arch: ArchivoDispersion) -> str:
        """RF-26.1: ISO 20022 PAIN.001 mínimo para ACH/Bre-B."""
        header = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Document xmlns="urn:iso:std:iso:20022:tech:xsd:pain.001.001.09">\n'
            '  <CstmrCdtTrfInitn>\n'
        )
        body = (
            f"    <GrpHdr>\n"
            f"      <MsgId>{arch.id}</MsgId>\n"
            f"      <NbOfTxs>{len(arch.lineas)}</NbOfTxs>\n"
            f"      <CtrlSum>{arch.total}</CtrlSum>\n"
            f"    </GrpHdr>\n"
        )
        for l in arch.lineas:
            body += (
                f"    <CdtTrfTxInf>\n"
                f"      <PmtId><EndToEndId>{l.referencia}</EndToEndId></PmtId>\n"
                f"      <Amt><InstdAmt Ccy=\"COP\">{l.valor}</InstdAmt></Amt>\n"
                f"      <CdtrAcct><Id><Othr><Id>{l.numero_cuenta}</Id></Othr></Id></CdtrAcct>\n"
                f"      <CdtrAgt><FinInstnId><BICFI>{l.banco_destino_codigo}</BICFI></FinInstnId></CdtrAgt>\n"
                f"    </CdtTrfTxInf>\n"
            )
        footer = "  </CstmrCdtTrfInitn>\n</Document>\n"
        return header + body + footer

    def generar_pagos_operadoras(
        self,
        libranzas_por_operadora: dict[str, list[dict]],
    ) -> list[PagoTercero]:
        """RF-26.5/26.6: archivo de pago por operadora de libranza."""
        pagos: list[PagoTercero] = []
        for runeol, lineas in libranzas_por_operadora.items():
            total = sum((Decimal(str(l["monto"])) for l in lineas), start=Decimal("0"))
            if total == 0:
                continue
            ref = f"LIBRANZAS-{runeol}"
            nombre = lineas[0].get("operadora", runeol)
            cuenta = lineas[0].get("cuenta_bancaria", "")
            pagos.append(
                PagoTercero(
                    nit=runeol,
                    nombre=nombre,
                    cuenta_bancaria=cuenta,
                    banco_codigo="001",
                    monto=total,
                    concepto="Libranzas período",
                    referencia=ref,
                )
            )
        return pagos

    def generar_pagos_embargos(
        self, descuentos_embargo: list[dict]
    ) -> list[PagoTercero]:
        """RF-26.7: comprobantes judiciales por embargo."""
        pagos: list[PagoTercero] = []
        for d in descuentos_embargo:
            if Decimal(str(d["monto"])) <= Decimal("0"):
                continue
            pagos.append(
                PagoTercero(
                    nit=d.get("despacho", "JUZGADO"),
                    nombre=d.get("despacho", "Juzgado"),
                    cuenta_bancaria=d["cuenta_judicial"],
                    banco_codigo="001",
                    monto=Decimal(str(d["monto"])),
                    concepto=f"Embargo proceso {d.get('numero_proceso', '')}",
                    referencia=d.get("numero_proceso", ""),
                )
            )
        return pagos
