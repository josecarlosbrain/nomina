"""Reportes Operacionales — listados filtrados, exportación."""
from __future__ import annotations
import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch


def generar_listado_pdf(titulo: str, columnas: list[str], filas: list[list[str]]) -> bytes:
    """Genera un PDF con tabla de datos filtrados."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = [
        Paragraph(titulo, styles["Heading1"]),
        Spacer(1, 12),
    ]
    if filas:
        data = [columnas] + filas
        t = Table(data)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#ecf0f1")]),
        ]))
        elements.append(t)
    else:
        elements.append(Paragraph("Sin datos.", styles["Normal"]))
    doc.build(elements)
    return buf.getvalue()


def generar_listado_csv(columnas: list[str], filas: list[list[str]]) -> bytes:
    """Genera CSV de datos."""
    import csv
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(columnas)
    writer.writerows(filas)
    return buf.getvalue().encode("utf-8")
