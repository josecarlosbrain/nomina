"""Expediente Digital — domain entities."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum
from typing import Optional
from uuid import UUID


class TipoDocumento(str, Enum):
    ACTA_POSESION = "acta_posesion"
    RESOLUCION = "resolucion"
    CERTIFICACION = "certificacion"
    SOPORTE_FORMACION = "soporte_formacion"
    EVALUACION = "evaluacion"
    ACTO_ADMINISTRATIVO = "acto_administrativo"
    OTRO = "otro"


ALLOWED_CONTENT_TYPES = ["application/pdf", "image/jpeg", "image/png"]
MAX_SIZE_MB = 10


@dataclass
class DocumentoExpediente:
    id: UUID
    tenant_id: UUID
    vinculacion_id: UUID
    tipo_documento: TipoDocumento
    nombre: str
    fecha_documento: date
    s3_key: str
    content_type: str
    tamano_bytes: int
    usuario_upload_id: UUID
    descripcion: Optional[str] = None
    deleted_at: Optional[datetime] = None

    def __post_init__(self):
        if self.tipo_documento == TipoDocumento.OTRO and not self.descripcion:
            raise ValueError("Descripción obligatoria para documentos tipo 'Otro'")
        if self.content_type not in ALLOWED_CONTENT_TYPES:
            raise ValueError(f"Tipo de archivo no permitido: {self.content_type}")
        max_bytes = MAX_SIZE_MB * 1024 * 1024
        if self.tamano_bytes > max_bytes:
            raise ValueError(f"Archivo excede {MAX_SIZE_MB}MB")


@dataclass
class VinculacionDocumento:
    id: UUID
    tenant_id: UUID
    documento_id: UUID
    entidad_tipo: str
    entidad_id: UUID
