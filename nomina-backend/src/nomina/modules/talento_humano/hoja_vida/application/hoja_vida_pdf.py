"""Hoja de Vida — PDF generation with ReportLab."""
from __future__ import annotations

import io
from datetime import date

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from ..domain.entities import HojaVidaCompleta


def generar_pdf_hoja_vida(hv: HojaVidaCompleta) -> bytes:
    """Genera PDF completo de la hoja de vida."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, topMargin=0.5 * inch, bottomMargin=0.5 * inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("HVTitle", parent=styles["Heading1"], fontSize=16, alignment=1)
    h2 = ParagraphStyle("HVH2", parent=styles["Heading2"], fontSize=12, spaceAfter=6)
    normal = styles["Normal"]

    elements = []

    # Header
    elements.append(Paragraph("HOJA DE VIDA", title_style))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(
        f"<b>{hv.nombres} {hv.apellidos}</b> — C.C. {hv.cedula}", normal,
    ))
    elements.append(Paragraph(f"Fecha de generación: {date.today().isoformat()}", normal))
    elements.append(Spacer(1, 18))

    # Formacion academica
    elements.append(Paragraph("FORMACIÓN ACADÉMICA", h2))
    if hv.formacion:
        data = [["Título", "Institución", "Nivel", "Fecha", "Estado"]]
        for f in hv.formacion:
            estado = "En curso" if f.en_curso else "Graduado"
            fecha = f.fecha_grado.isoformat() if f.fecha_grado else "—"
            data.append([f.titulo, f.institucion, "", fecha, estado])
        t = Table(data, colWidths=[2 * inch, 2 * inch, 0.8 * inch, 0.9 * inch, 0.8 * inch])
        t.setStyle(_table_style())
        elements.append(t)
    else:
        elements.append(Paragraph("Sin registros de formación.", normal))
    elements.append(Spacer(1, 12))

    # Experiencia
    elements.append(Paragraph("EXPERIENCIA LABORAL", h2))
    if hv.experiencia:
        data = [["Cargo", "Entidad", "Tipo", "Desde", "Hasta", "Meses"]]
        for e in hv.experiencia:
            hasta = e.fecha_hasta.isoformat() if e.fecha_hasta else "Actual"
            data.append([
                e.cargo, e.entidad, e.tipo.value,
                e.fecha_desde.isoformat(), hasta, str(e.meses_experiencia()),
            ])
        t = Table(data, colWidths=[1.5 * inch, 1.5 * inch, 0.7 * inch, 0.8 * inch, 0.8 * inch, 0.5 * inch])
        t.setStyle(_table_style())
        elements.append(t)
    else:
        elements.append(Paragraph("Sin registros de experiencia.", normal))
    elements.append(Spacer(1, 12))

    # Tarjeta profesional
    if hv.tarjeta_profesional:
        tp = hv.tarjeta_profesional
        elements.append(Paragraph("TARJETA PROFESIONAL", h2))
        elements.append(Paragraph(
            f"Nº {tp.numero} — {tp.entidad_expedidora} — "
            f"Expedida: {tp.fecha_expedicion.isoformat()}"
            + (f" — Vence: {tp.vigencia_hasta.isoformat()}" if tp.vigencia_hasta else ""),
            normal,
        ))
        elements.append(Spacer(1, 12))

    # Competencias
    if hv.competencias:
        elements.append(Paragraph("COMPETENCIAS", h2))
        data = [["Competencia ID", "Nivel de Dominio"]]
        for c in hv.competencias:
            data.append([str(c.competencia_id)[:8] + "...", c.nivel_dominio.value])
        t = Table(data, colWidths=[3 * inch, 2 * inch])
        t.setStyle(_table_style())
        elements.append(t)
        elements.append(Spacer(1, 12))

    # Certificaciones
    if hv.certificaciones:
        elements.append(Paragraph("CERTIFICACIONES", h2))
        data = [["Nombre", "Entidad", "Fecha", "Vigencia"]]
        for c in hv.certificaciones:
            vig = c.vigencia_hasta.isoformat() if c.vigencia_hasta else "Indefinida"
            data.append([c.nombre, c.entidad_certificadora, c.fecha_obtencion.isoformat(), vig])
        t = Table(data, colWidths=[2 * inch, 2 * inch, 1 * inch, 1 * inch])
        t.setStyle(_table_style())
        elements.append(t)
        elements.append(Spacer(1, 12))

    # Totales
    elements.append(Paragraph("RESUMEN", h2))
    nivel_nombre = hv.nivel_educativo_maximo.nombre if hv.nivel_educativo_maximo else "N/A"
    elements.append(Paragraph(f"Nivel educativo máximo: <b>{nivel_nombre}</b>", normal))
    elements.append(Paragraph(f"Experiencia total: <b>{hv.total_meses_experiencia} meses</b>", normal))
    elements.append(Paragraph(f"Experiencia pública: <b>{hv.total_meses_experiencia_publica} meses</b>", normal))
    elements.append(Paragraph(f"Experiencia privada: <b>{hv.total_meses_experiencia_privada} meses</b>", normal))

    doc.build(elements)
    return buf.getvalue()


def _table_style() -> TableStyle:
    return TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("FONTSIZE", (0, 1), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#ecf0f1")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ])
