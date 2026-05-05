"""Datos Institucionales — domain entities."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
from uuid import UUID

@dataclass
class Entidad:
    id: UUID
    tenant_id: UUID
    nit: str
    razon_social: str
    representante_legal: Optional[str] = None
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    logo_key: Optional[str] = None  # S3 key
