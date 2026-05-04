"""M31 — PdfService: genera documentos PDF de nómina.

Genera certificados laborales, cartas de ingreso/retiro, comprobantes de liquidación.
Usa reportlab para generación programática de PDFs.
"""
from __future__ import annotations

import io
from datetime import date
from decimal import Decimal

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib import colors

from ..domain.documento import DatosEmpresa, DatosEmpleado, TipoDocumentoGenerado


def _fmt_cop(val) -> str:
    """Format COP currency."""
    n = int(val) if isinstance(val, (int, float, Decimal)) else int(val)
    return f"${n:,.0f}".replace(",", ".")


def _fmt_date(d: date) -> str:
    """Format date in Spanish."""
    meses = [
        "enero", "febrero", "marzo", "abril", "mayo", "junio",
        "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
    ]
    return f"{d.day} de {meses[d.month - 1]} de {d.year}"


class PdfService:
    """Servicio de generación de documentos PDF para nómina colombiana."""

    def generar_certificado_laboral(
        self,
        empresa: DatosEmpresa,
        empleado: DatosEmpleado,
        fecha_expedicion: date,
        salario_letras: str = "",
    ) -> bytes:
        """Genera certificado laboral en PDF. Returns PDF bytes."""
        buf = io.BytesIO()
        doc = SimpleDocTemplate(
            buf, pagesize=letter,
            topMargin=3 * cm, bottomMargin=2 * cm,
            leftMargin=2.5 * cm, rightMargin=2.5 * cm,
        )
        styles = getSampleStyleSheet()
        story: list = []

        # Styles
        title_style = ParagraphStyle(
            "TitleCert", parent=styles["Title"], fontSize=14, spaceAfter=20,
        )
        body_style = ParagraphStyle(
            "BodyCert", parent=styles["Normal"], fontSize=11,
            leading=16, alignment=TA_JUSTIFY, spaceAfter=12,
        )
        center_style = ParagraphStyle(
            "CenterCert", parent=styles["Normal"], fontSize=11,
            alignment=TA_CENTER, spaceAfter=8,
        )
        firma_style = ParagraphStyle(
            "FirmaCert", parent=styles["Normal"], fontSize=10,
            alignment=TA_CENTER, spaceBefore=40,
        )

        # Header
        story.append(Paragraph(empresa.razon_social.upper(), title_style))
        story.append(Paragraph(f"NIT: {empresa.nit}", center_style))
        story.append(Paragraph(
            f"{empresa.direccion} — {empresa.ciudad}", center_style,
        ))
        story.append(Spacer(1, 1 * cm))

        # Title
        story.append(Paragraph("CERTIFICACIÓN LABORAL", title_style))
        story.append(Spacer(1, 0.5 * cm))

        # Determine status
        if empleado.fecha_retiro:
            estado_texto = (
                f"prestó sus servicios desde el {_fmt_date(empleado.fecha_ingreso)} "
                f"hasta el {_fmt_date(empleado.fecha_retiro)}"
            )
        else:
            estado_texto = (
                f"presta sus servicios desde el {_fmt_date(empleado.fecha_ingreso)} "
                f"y a la fecha continúa vinculado(a)"
            )

        # Body
        body = (
            f"El suscrito representante legal de <b>{empresa.razon_social}</b>, "
            f"identificada con NIT {empresa.nit}, certifica que:<br/><br/>"
            f"<b>{empleado.nombres} {empleado.apellidos}</b>, identificado(a) con "
            f"{empleado.tipo_documento} No. {empleado.documento}, {estado_texto}, "
            f"desempeñando el cargo de <b>{empleado.cargo}</b>, "
            f"con un salario mensual de <b>{_fmt_cop(empleado.salario_base)}</b>"
            f"{' (' + salario_letras + ')' if salario_letras else ''}, "
            f"vinculado(a) mediante contrato de trabajo a término "
            f"{empleado.tipo_contrato.lower().replace('_', ' ')}."
        )
        story.append(Paragraph(body, body_style))
        story.append(Spacer(1, 0.3 * cm))

        story.append(Paragraph(
            f"La presente certificación se expide a solicitud del interesado(a) "
            f"en {empresa.ciudad}, a los {_fmt_date(fecha_expedicion)}.",
            body_style,
        ))
        story.append(Spacer(1, 0.3 * cm))
        story.append(Paragraph("Cordialmente,", body_style))

        # Signature
        story.append(Spacer(1, 1.5 * cm))
        story.append(HRFlowable(width="40%", thickness=1, color=colors.black))
        story.append(Paragraph(
            f"<b>{empresa.representante_legal}</b>", firma_style,
        ))
        story.append(Paragraph(empresa.cargo_representante, firma_style))
        story.append(Paragraph(f"{empresa.razon_social}", firma_style))

        doc.build(story)
        return buf.getvalue()

    def generar_carta_ingreso(
        self,
        empresa: DatosEmpresa,
        empleado: DatosEmpleado,
        fecha_expedicion: date,
    ) -> bytes:
        """Genera carta de vinculación/ingreso en PDF."""
        buf = io.BytesIO()
        doc = SimpleDocTemplate(
            buf, pagesize=letter,
            topMargin=3 * cm, bottomMargin=2 * cm,
            leftMargin=2.5 * cm, rightMargin=2.5 * cm,
        )
        styles = getSampleStyleSheet()
        story: list = []

        title_style = ParagraphStyle(
            "TitleIng", parent=styles["Title"], fontSize=14, spaceAfter=20,
        )
        body_style = ParagraphStyle(
            "BodyIng", parent=styles["Normal"], fontSize=11,
            leading=16, alignment=TA_JUSTIFY, spaceAfter=12,
        )
        center_style = ParagraphStyle(
            "CenterIng", parent=styles["Normal"], fontSize=11,
            alignment=TA_CENTER, spaceAfter=8,
        )

        story.append(Paragraph(empresa.razon_social.upper(), title_style))
        story.append(Paragraph(f"NIT: {empresa.nit}", center_style))
        story.append(Spacer(1, 1 * cm))
        story.append(Paragraph(
            f"{empresa.ciudad}, {_fmt_date(fecha_expedicion)}", body_style,
        ))
        story.append(Spacer(1, 0.5 * cm))

        story.append(Paragraph("Señor(a)", body_style))
        story.append(Paragraph(
            f"<b>{empleado.nombres} {empleado.apellidos}</b>", body_style,
        ))
        story.append(Paragraph(
            f"{empleado.tipo_documento} {empleado.documento}", body_style,
        ))
        story.append(Spacer(1, 0.5 * cm))

        story.append(Paragraph("<b>Ref: Vinculación laboral</b>", body_style))
        story.append(Spacer(1, 0.3 * cm))

        body = (
            f"Nos permitimos informarle que a partir del "
            f"<b>{_fmt_date(empleado.fecha_ingreso)}</b>, "
            f"usted ha sido vinculado(a) a <b>{empresa.razon_social}</b> para desempeñar "
            f"el cargo de <b>{empleado.cargo}</b>, "
            f"con una asignación salarial mensual de "
            f"<b>{_fmt_cop(empleado.salario_base)}</b>, "
            f"mediante contrato a término "
            f"{empleado.tipo_contrato.lower().replace('_', ' ')}.<br/><br/>"
            f"Le damos la bienvenida y le deseamos éxitos en sus funciones."
        )
        story.append(Paragraph(body, body_style))
        story.append(Spacer(1, 0.5 * cm))
        story.append(Paragraph("Atentamente,", body_style))
        story.append(Spacer(1, 1.5 * cm))
        story.append(Paragraph(
            f"<b>{empresa.representante_legal}</b>", center_style,
        ))
        story.append(Paragraph(empresa.cargo_representante, center_style))

        doc.build(story)
        return buf.getvalue()

    def generar_carta_retiro(
        self,
        empresa: DatosEmpresa,
        empleado: DatosEmpleado,
        fecha_expedicion: date,
        motivo: str = "",
    ) -> bytes:
        """Genera carta de retiro/terminación en PDF."""
        buf = io.BytesIO()
        doc = SimpleDocTemplate(
            buf, pagesize=letter,
            topMargin=3 * cm, bottomMargin=2 * cm,
            leftMargin=2.5 * cm, rightMargin=2.5 * cm,
        )
        styles = getSampleStyleSheet()
        story: list = []

        title_style = ParagraphStyle(
            "TitleRet", parent=styles["Title"], fontSize=14, spaceAfter=20,
        )
        body_style = ParagraphStyle(
            "BodyRet", parent=styles["Normal"], fontSize=11,
            leading=16, alignment=TA_JUSTIFY, spaceAfter=12,
        )
        center_style = ParagraphStyle(
            "CenterRet", parent=styles["Normal"], fontSize=11,
            alignment=TA_CENTER, spaceAfter=8,
        )

        story.append(Paragraph(empresa.razon_social.upper(), title_style))
        story.append(Paragraph(f"NIT: {empresa.nit}", center_style))
        story.append(Spacer(1, 1 * cm))
        story.append(Paragraph(
            f"{empresa.ciudad}, {_fmt_date(fecha_expedicion)}", body_style,
        ))
        story.append(Spacer(1, 0.5 * cm))

        story.append(Paragraph("Señor(a)", body_style))
        story.append(Paragraph(
            f"<b>{empleado.nombres} {empleado.apellidos}</b>", body_style,
        ))
        story.append(Spacer(1, 0.5 * cm))

        story.append(Paragraph(
            "<b>Ref: Terminación del contrato de trabajo</b>", body_style,
        ))
        story.append(Spacer(1, 0.3 * cm))

        motivo_texto = f" por {motivo}" if motivo else ""
        body = (
            f"Por medio de la presente le comunicamos que su contrato de trabajo con "
            f"<b>{empresa.razon_social}</b> termina a partir del "
            f"<b>{_fmt_date(empleado.fecha_retiro)}</b>{motivo_texto}.<br/><br/>"
            f"Durante su vinculación, desde el {_fmt_date(empleado.fecha_ingreso)}, "
            f"desempeñó el cargo de <b>{empleado.cargo}</b>.<br/><br/>"
            f"Le informamos que su liquidación de prestaciones sociales y demás conceptos "
            f"a que haya lugar serán liquidados conforme a la ley y puestos a su disposición "
            f"en los términos legales establecidos."
        )
        story.append(Paragraph(body, body_style))
        story.append(Spacer(1, 0.5 * cm))
        story.append(Paragraph("Atentamente,", body_style))
        story.append(Spacer(1, 1.5 * cm))
        story.append(Paragraph(
            f"<b>{empresa.representante_legal}</b>", center_style,
        ))
        story.append(Paragraph(empresa.cargo_representante, center_style))

        doc.build(story)
        return buf.getvalue()

    def generar_comprobante_liquidacion(
        self,
        empresa: DatosEmpresa,
        empleado: DatosEmpleado,
        fecha_expedicion: date,
        liquidacion: dict,
    ) -> bytes:
        """Genera comprobante de liquidación definitiva en PDF.

        liquidacion dict keys: cesantias, intereses_cesantias, prima_servicios,
        vacaciones, indemnizacion_moratoria, total, dias_trabajados.
        """
        buf = io.BytesIO()
        doc = SimpleDocTemplate(
            buf, pagesize=letter,
            topMargin=2.5 * cm, bottomMargin=2 * cm,
            leftMargin=2.5 * cm, rightMargin=2.5 * cm,
        )
        styles = getSampleStyleSheet()
        story: list = []

        title_style = ParagraphStyle(
            "TitleLiq", parent=styles["Title"], fontSize=14, spaceAfter=12,
        )
        body_style = ParagraphStyle(
            "BodyLiq", parent=styles["Normal"], fontSize=11,
            leading=14, alignment=TA_JUSTIFY, spaceAfter=8,
        )
        center_style = ParagraphStyle(
            "CenterLiq", parent=styles["Normal"], fontSize=11,
            alignment=TA_CENTER, spaceAfter=8,
        )
        right_style = ParagraphStyle(
            "RightLiq", parent=styles["Normal"], fontSize=11,
            alignment=TA_RIGHT,
        )

        story.append(Paragraph(empresa.razon_social.upper(), title_style))
        story.append(Paragraph(f"NIT: {empresa.nit}", center_style))
        story.append(Spacer(1, 0.5 * cm))
        story.append(Paragraph(
            "COMPROBANTE DE LIQUIDACIÓN DEFINITIVA DE PRESTACIONES SOCIALES",
            title_style,
        ))
        story.append(Spacer(1, 0.5 * cm))

        # Employee info table
        info_data = [
            ["Empleado:", f"{empleado.nombres} {empleado.apellidos}"],
            ["Documento:", f"{empleado.tipo_documento} {empleado.documento}"],
            ["Cargo:", empleado.cargo],
            ["Fecha ingreso:", _fmt_date(empleado.fecha_ingreso)],
            [
                "Fecha retiro:",
                _fmt_date(empleado.fecha_retiro) if empleado.fecha_retiro else "N/A",
            ],
            ["Días trabajados:", str(liquidacion.get("dias_trabajados", 0))],
            ["Salario base liquidación:", _fmt_cop(empleado.salario_base)],
        ]
        info_table = Table(info_data, colWidths=[4 * cm, 12 * cm])
        info_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(info_table)
        story.append(Spacer(1, 0.8 * cm))

        # Liquidation detail table
        detail_data = [
            ["Concepto", "Valor"],
            [
                "Cesantías (CST Art. 249)",
                _fmt_cop(liquidacion.get("cesantias", 0)),
            ],
            [
                "Intereses sobre cesantías (Ley 52/1975)",
                _fmt_cop(liquidacion.get("intereses_cesantias", 0)),
            ],
            [
                "Prima de servicios (CST Art. 306)",
                _fmt_cop(liquidacion.get("prima_servicios", 0)),
            ],
            [
                "Vacaciones compensadas (CST Art. 186)",
                _fmt_cop(liquidacion.get("vacaciones", 0)),
            ],
        ]
        indem = liquidacion.get("indemnizacion_moratoria", 0)
        if indem and float(indem) > 0:
            detail_data.append([
                "Indemnización moratoria (CST Art. 65)",
                _fmt_cop(indem),
            ])
        detail_data.append(["", ""])
        detail_data.append([
            "TOTAL A PAGAR",
            _fmt_cop(liquidacion.get("total", 0)),
        ])

        detail_table = Table(detail_data, colWidths=[10 * cm, 6 * cm])
        detail_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("ALIGN", (1, 0), (1, -1), "RIGHT"),
            ("LINEBELOW", (0, 0), (-1, 0), 1, colors.black),
            ("LINEABOVE", (0, -1), (-1, -1), 1, colors.black),
            ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(detail_table)
        story.append(Spacer(1, 1 * cm))

        story.append(Paragraph(
            f"Expedido en {empresa.ciudad}, a los {_fmt_date(fecha_expedicion)}.",
            body_style,
        ))
        story.append(Spacer(1, 1.5 * cm))

        # Signatures
        sig_data = [
            ["_" * 30, "_" * 30],
            [empresa.representante_legal, f"{empleado.nombres} {empleado.apellidos}"],
            [empresa.cargo_representante, f"{empleado.tipo_documento} {empleado.documento}"],
            ["Empleador", "Trabajador"],
        ]
        sig_table = Table(sig_data, colWidths=[8 * cm, 8 * cm])
        sig_table.setStyle(TableStyle([
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
        ]))
        story.append(sig_table)

        doc.build(story)
        return buf.getvalue()
