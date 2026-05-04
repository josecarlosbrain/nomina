"""Expediente Digital — SQLAlchemy async repositories."""
from __future__ import annotations

from datetime import date
from typing import Optional
from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.entities import DocumentoExpediente, TipoDocumento, VinculacionDocumento
from .orm import DocumentoExpedienteModel, VinculacionDocumentoModel


class DocumentoRepository:
    def __init__(self, session: AsyncSession):
        self._s = session

    async def save(self, e: DocumentoExpediente) -> DocumentoExpediente:
        m = DocumentoExpedienteModel(
            id=e.id, tenant_id=e.tenant_id, vinculacion_id=e.vinculacion_id,
            tipo_documento=e.tipo_documento.value, nombre=e.nombre,
            descripcion=e.descripcion, fecha_documento=e.fecha_documento,
            s3_key=e.s3_key, content_type=e.content_type,
            tamano_bytes=e.tamano_bytes, usuario_upload_id=e.usuario_upload_id,
        )
        self._s.add(m)
        await self._s.flush()
        return e

    async def get(self, id: UUID) -> Optional[DocumentoExpediente]:
        row = await self._s.get(DocumentoExpedienteModel, id)
        if not row or row.deleted_at is not None:
            return None
        return _doc_to_domain(row)

    async def listar(
        self,
        vinculacion_id: UUID,
        tipo: Optional[TipoDocumento] = None,
        fecha_desde: Optional[date] = None,
        fecha_hasta: Optional[date] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[DocumentoExpediente], int]:
        q = select(DocumentoExpedienteModel).where(
            DocumentoExpedienteModel.vinculacion_id == vinculacion_id,
            DocumentoExpedienteModel.deleted_at.is_(None),
        )
        if tipo:
            q = q.where(DocumentoExpedienteModel.tipo_documento == tipo.value)
        if fecha_desde:
            q = q.where(DocumentoExpedienteModel.fecha_documento >= fecha_desde)
        if fecha_hasta:
            q = q.where(DocumentoExpedienteModel.fecha_documento <= fecha_hasta)

        count_q = select(func.count()).select_from(q.subquery())
        total = (await self._s.execute(count_q)).scalar() or 0

        q = q.order_by(DocumentoExpedienteModel.fecha_documento.desc())
        q = q.offset((page - 1) * page_size).limit(page_size)
        rows = (await self._s.execute(q)).scalars().all()

        return [_doc_to_domain(r) for r in rows], total

    async def buscar(
        self,
        query: str,
        tipo: Optional[TipoDocumento] = None,
        vinculacion_id: Optional[UUID] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[DocumentoExpediente], int]:
        q = select(DocumentoExpedienteModel).where(
            DocumentoExpedienteModel.deleted_at.is_(None),
        )
        if vinculacion_id:
            q = q.where(DocumentoExpedienteModel.vinculacion_id == vinculacion_id)
        if tipo:
            q = q.where(DocumentoExpedienteModel.tipo_documento == tipo.value)
        if query:
            pattern = f"%{query}%"
            q = q.where(
                DocumentoExpedienteModel.nombre.ilike(pattern)
                | DocumentoExpedienteModel.descripcion.ilike(pattern)
            )

        count_q = select(func.count()).select_from(q.subquery())
        total = (await self._s.execute(count_q)).scalar() or 0

        q = q.order_by(DocumentoExpedienteModel.fecha_documento.desc())
        q = q.offset((page - 1) * page_size).limit(page_size)
        rows = (await self._s.execute(q)).scalars().all()

        return [_doc_to_domain(r) for r in rows], total

    async def soft_delete(self, id: UUID) -> None:
        row = await self._s.get(DocumentoExpedienteModel, id)
        if row:
            from datetime import datetime, timezone
            row.deleted_at = datetime.now(timezone.utc)
            await self._s.flush()


class VinculacionDocumentoRepository:
    def __init__(self, session: AsyncSession):
        self._s = session

    async def save(self, e: VinculacionDocumento) -> VinculacionDocumento:
        m = VinculacionDocumentoModel(
            id=e.id, tenant_id=e.tenant_id, documento_id=e.documento_id,
            entidad_tipo=e.entidad_tipo, entidad_id=e.entidad_id,
        )
        self._s.add(m)
        await self._s.flush()
        return e

    async def listar_por_documento(self, documento_id: UUID) -> list[VinculacionDocumento]:
        q = select(VinculacionDocumentoModel).where(
            VinculacionDocumentoModel.documento_id == documento_id,
        )
        rows = (await self._s.execute(q)).scalars().all()
        return [_vinc_to_domain(r) for r in rows]


def _doc_to_domain(r: DocumentoExpedienteModel) -> DocumentoExpediente:
    return DocumentoExpediente(
        id=r.id, tenant_id=r.tenant_id, vinculacion_id=r.vinculacion_id,
        tipo_documento=TipoDocumento(r.tipo_documento), nombre=r.nombre,
        descripcion=r.descripcion, fecha_documento=r.fecha_documento,
        s3_key=r.s3_key, content_type=r.content_type,
        tamano_bytes=r.tamano_bytes, usuario_upload_id=r.usuario_upload_id,
        deleted_at=r.deleted_at,
    )


def _vinc_to_domain(r: VinculacionDocumentoModel) -> VinculacionDocumento:
    return VinculacionDocumento(
        id=r.id, tenant_id=r.tenant_id, documento_id=r.documento_id,
        entidad_tipo=r.entidad_tipo, entidad_id=r.entidad_id,
    )
