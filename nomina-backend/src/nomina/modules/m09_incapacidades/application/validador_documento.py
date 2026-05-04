"""Validador de documentos de incapacidad.

Extrae texto de un PDF (local o URL), busca campos clave con regex y compara
contra los datos ingresados por el usuario. Devuelve un reporte de coincidencias
y discrepancias por campo.

Campos que intenta extraer del documento:
- Cédula / identificación del paciente
- Fechas de inicio y fin
- Número de días
- Diagnóstico / tipo de incapacidad
- IBC (si aparece)
"""
from __future__ import annotations

import io
import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal
from typing import Optional

import pdfplumber


@dataclass
class CampoValidado:
    campo: str
    valor_ingresado: str
    valor_documento: str | None
    coincide: bool | None  # None si no se pudo extraer
    observacion: str = ""


@dataclass
class ResultadoValidacion:
    archivo: str
    texto_extraido_chars: int
    campos: list[CampoValidado] = field(default_factory=list)
    errores_extraccion: list[str] = field(default_factory=list)

    @property
    def pct_coincidencia(self) -> float:
        evaluados = [c for c in self.campos if c.coincide is not None]
        if not evaluados:
            return 0
        return sum(1 for c in evaluados if c.coincide) / len(evaluados) * 100

    def to_dict(self) -> dict:
        return {
            "archivo": self.archivo,
            "texto_extraido_chars": self.texto_extraido_chars,
            "pct_coincidencia": round(self.pct_coincidencia, 1),
            "campos": [
                {
                    "campo": c.campo,
                    "valor_ingresado": c.valor_ingresado,
                    "valor_documento": c.valor_documento,
                    "coincide": c.coincide,
                    "observacion": c.observacion,
                }
                for c in self.campos
            ],
            "errores_extraccion": self.errores_extraccion,
        }


# ---- Extracción ----

def extraer_texto_pdf(pdf_bytes: bytes) -> str:
    """Extrae todo el texto de un PDF usando pdfplumber."""
    text_parts = []
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text_parts.append(t)
    return "\n".join(text_parts)


# ---- Patrones regex ----

_PAT_CEDULA = re.compile(r'(?:c[ée]dula|cc|documento|identificaci[oó]n)[:\s#]*(\d{5,12})', re.IGNORECASE)
_PAT_FECHA = re.compile(r'(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{2,4})')
_PAT_DIAS = re.compile(r'(\d{1,3})\s*(?:d[ií]as?|dias)', re.IGNORECASE)
_PAT_DIAGNOSTICO = re.compile(
    r'(?:diagn[oó]stico|dx|cie|ppal)[:\s]*([A-Z]\d{2,3}[\.\d]*\s*[\w\s,]+)',
    re.IGNORECASE,
)
_PAT_IBC = re.compile(r'(?:ibc|ingreso\s+base|salario)[:\s$]*[\$]?\s*([\d.,]+)', re.IGNORECASE)

_TIPO_KEYWORDS = {
    "ENFERMEDAD_GENERAL": ["enfermedad general", "enfermedad comun", "eg"],
    "ACCIDENTE_TRABAJO": ["accidente de trabajo", "accidente trabajo", "atep", "at"],
    "ENFERMEDAD_LABORAL": ["enfermedad laboral", "enfermedad profesional", "el"],
    "LICENCIA_MATERNIDAD": ["maternidad", "licencia maternidad", "prenatal"],
    "LICENCIA_PATERNIDAD": ["paternidad", "licencia paternidad"],
}


def _parse_fecha(m: re.Match) -> Optional[date]:
    d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if y < 100:
        y += 2000
    if d > 31:
        d, y = y, d  # Swap si año viene primero
    try:
        return date(y, mo, d)
    except ValueError:
        try:
            return date(y, d, mo)  # Swap día/mes
        except ValueError:
            return None


def _extraer_cedula(texto: str) -> Optional[str]:
    m = _PAT_CEDULA.search(texto)
    return m.group(1) if m else None


def _extraer_fechas(texto: str) -> list[date]:
    fechas = []
    for m in _PAT_FECHA.finditer(texto):
        f = _parse_fecha(m)
        if f and date(2020, 1, 1) <= f <= date(2030, 12, 31):
            fechas.append(f)
    return sorted(set(fechas))


def _extraer_dias(texto: str) -> Optional[int]:
    m = _PAT_DIAS.search(texto)
    return int(m.group(1)) if m else None


def _extraer_tipo(texto: str) -> Optional[str]:
    lower = texto.lower()
    for tipo, keywords in _TIPO_KEYWORDS.items():
        for kw in keywords:
            if kw in lower:
                return tipo
    return None


def _extraer_ibc(texto: str) -> Optional[Decimal]:
    m = _PAT_IBC.search(texto)
    if m:
        raw = m.group(1).replace(".", "").replace(",", ".")
        try:
            return Decimal(raw)
        except (ValueError, ArithmeticError):
            pass
    return None


# ---- Validación principal ----

def validar_incapacidad_contra_documento(
    pdf_bytes: bytes,
    archivo_nombre: str,
    cedula_ingresada: str,
    tipo_ingresado: str,
    fecha_inicio_ingresada: date,
    fecha_fin_ingresada: date,
    ibc_ingresado: Decimal,
) -> ResultadoValidacion:
    """Extrae datos del PDF y compara contra los datos ingresados."""
    resultado = ResultadoValidacion(
        archivo=archivo_nombre,
        texto_extraido_chars=0,
    )

    try:
        texto = extraer_texto_pdf(pdf_bytes)
    except Exception as exc:
        resultado.errores_extraccion.append(f"Error extrayendo texto: {exc}")
        return resultado

    resultado.texto_extraido_chars = len(texto)

    if not texto.strip():
        resultado.errores_extraccion.append(
            "El PDF no contiene texto extraíble (puede ser imagen escaneada). "
            "Se requiere OCR para validar."
        )
        return resultado

    # 1. Cédula
    ced_doc = _extraer_cedula(texto)
    resultado.campos.append(CampoValidado(
        campo="Cédula",
        valor_ingresado=cedula_ingresada,
        valor_documento=ced_doc,
        coincide=ced_doc == cedula_ingresada if ced_doc else None,
        observacion="" if ced_doc else "No se encontró número de cédula en el documento",
    ))

    # 2. Tipo de incapacidad
    tipo_doc = _extraer_tipo(texto)
    resultado.campos.append(CampoValidado(
        campo="Tipo de incapacidad",
        valor_ingresado=tipo_ingresado,
        valor_documento=tipo_doc,
        coincide=tipo_doc == tipo_ingresado if tipo_doc else None,
        observacion="" if tipo_doc else "No se pudo identificar el tipo en el texto",
    ))

    # 3. Fechas
    fechas_doc = _extraer_fechas(texto)
    dias_ingresados = (fecha_fin_ingresada - fecha_inicio_ingresada).days + 1

    fecha_inicio_ok = None
    fecha_fin_ok = None
    if len(fechas_doc) >= 2:
        fecha_inicio_ok = fecha_inicio_ingresada in fechas_doc
        fecha_fin_ok = fecha_fin_ingresada in fechas_doc
    elif len(fechas_doc) == 1:
        fecha_inicio_ok = fecha_inicio_ingresada == fechas_doc[0]

    resultado.campos.append(CampoValidado(
        campo="Fecha inicio",
        valor_ingresado=str(fecha_inicio_ingresada),
        valor_documento=str(fechas_doc[0]) if fechas_doc else None,
        coincide=fecha_inicio_ok,
        observacion=f"{len(fechas_doc)} fecha(s) encontradas en el documento" if fechas_doc else "No se encontraron fechas",
    ))

    resultado.campos.append(CampoValidado(
        campo="Fecha fin",
        valor_ingresado=str(fecha_fin_ingresada),
        valor_documento=str(fechas_doc[-1]) if len(fechas_doc) >= 2 else None,
        coincide=fecha_fin_ok,
        observacion="" if len(fechas_doc) >= 2 else "No se encontró segunda fecha",
    ))

    # 4. Días
    dias_doc = _extraer_dias(texto)
    resultado.campos.append(CampoValidado(
        campo="Días",
        valor_ingresado=str(dias_ingresados),
        valor_documento=str(dias_doc) if dias_doc else None,
        coincide=dias_doc == dias_ingresados if dias_doc else None,
        observacion="" if dias_doc else "No se encontró cantidad de días",
    ))

    # 5. IBC
    ibc_doc = _extraer_ibc(texto)
    ibc_ok = None
    if ibc_doc is not None:
        # Tolerancia de ±1% por redondeo
        diff = abs(ibc_doc - ibc_ingresado)
        ibc_ok = diff <= ibc_ingresado * Decimal("0.01")
    resultado.campos.append(CampoValidado(
        campo="IBC",
        valor_ingresado=str(ibc_ingresado),
        valor_documento=str(ibc_doc) if ibc_doc else None,
        coincide=ibc_ok,
        observacion="" if ibc_doc else "IBC no encontrado en el documento (campo opcional en certificados)",
    ))

    return resultado
