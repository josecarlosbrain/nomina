"""M33 — Router /migracion: agente de migración con chat LLM."""
from __future__ import annotations

import csv
import io
import os
from datetime import datetime, timezone
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, Header, HTTPException, UploadFile, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.agente_migracion import AgenteMigracion, PASOS
from ..infrastructure.llm_client import LLMClient, LLMConfig
from ..infrastructure.orm import (
    ConfigLLMModel,
    MensajeMigracionModel,
    SesionMigracionModel,
)

UPLOADS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "uploads", "migracion")
os.makedirs(UPLOADS_DIR, exist_ok=True)


# ----- Schemas -----

class ConfigLLMIn(BaseModel):
    proveedor: str  # openai, anthropic, ollama
    api_key: str
    modelo: str
    endpoint: str | None = None


class ConfigLLMOut(BaseModel):
    id: UUID
    proveedor: str
    modelo: str
    endpoint: str | None
    activo: bool


class MensajeIn(BaseModel):
    contenido: str


class MensajeOut(BaseModel):
    id: UUID
    rol: str
    contenido: str
    created_at: str


class SesionOut(BaseModel):
    id: UUID
    estado: str
    paso_actual: str
    archivo_nombre: str | None
    conceptos_detectados: list
    resumen: dict
    mensajes: list[MensajeOut]


# ----- Deps -----

async def _get_session() -> AsyncSession:  # pragma: no cover
    raise NotImplementedError


async def _get_tenant_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    from ....core.tenant.domain.tenant_context import TenantContext
    ctx = TenantContext.current()
    if ctx is not None and ctx.tenant_id is not None:
        return ctx.tenant_id
    if x_tenant_id is None:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "X-Tenant-Id requerido")
    return UUID(x_tenant_id)


async def _get_llm(session: AsyncSession, tenant_id: UUID) -> LLMClient:
    stmt = select(ConfigLLMModel).where(
        ConfigLLMModel.activo == True,
    ).order_by(ConfigLLMModel.created_at.desc()).limit(1)
    row = (await session.execute(stmt)).scalar_one_or_none()
    if row is None:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "No hay LLM configurado. Configure uno en /api/v1/migracion/config-llm",
        )
    return LLMClient(LLMConfig(
        proveedor=row.proveedor,
        api_key=row.api_key,
        modelo=row.modelo,
        endpoint=row.endpoint,
    ))


# ----- Router -----

def create_router() -> APIRouter:
    router = APIRouter(prefix="/migracion", tags=["migracion"])

    # === Config LLM ===

    @router.get("/config-llm", response_model=list[ConfigLLMOut])
    async def listar_config_llm(
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        stmt = select(ConfigLLMModel).order_by(ConfigLLMModel.created_at.desc())
        rows = (await session.execute(stmt)).scalars().all()
        return [ConfigLLMOut(
            id=r.id, proveedor=r.proveedor, modelo=r.modelo,
            endpoint=r.endpoint, activo=r.activo,
        ) for r in rows]

    @router.post("/config-llm", response_model=ConfigLLMOut, status_code=status.HTTP_201_CREATED)
    async def crear_config_llm(
        body: ConfigLLMIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        # Desactivar anteriores del mismo proveedor
        stmt = select(ConfigLLMModel).where(ConfigLLMModel.proveedor == body.proveedor)
        for r in (await session.execute(stmt)).scalars().all():
            r.activo = False

        row = ConfigLLMModel(
            id=uuid4(), tenant_id=tenant_id,
            proveedor=body.proveedor, api_key=body.api_key,
            modelo=body.modelo, endpoint=body.endpoint, activo=True,
        )
        session.add(row)
        await session.commit()
        return ConfigLLMOut(
            id=row.id, proveedor=row.proveedor, modelo=row.modelo,
            endpoint=row.endpoint, activo=row.activo,
        )

    # === Sesiones de migración ===

    @router.post("/sesiones", response_model=SesionOut, status_code=status.HTTP_201_CREATED)
    async def crear_sesion(
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        sesion = SesionMigracionModel(
            id=uuid4(), tenant_id=tenant_id,
            estado="ACTIVA", paso_actual="INICIO",
        )
        session.add(sesion)

        # Mensaje inicial del agente
        msg = MensajeMigracionModel(
            id=uuid4(), sesion_id=sesion.id, rol="assistant",
            contenido="Bienvenido al agente de migración. Suba un archivo Excel o CSV con los datos del sistema anterior. Puedo analizar:\n\n"
            "- **Empleados** (datos personales y laborales)\n"
            "- **Historial salarial** (cambios de salario)\n"
            "- **Vacaciones** (saldos)\n"
            "- **Embargos y libranzas** activos\n"
            "- **Acumulados** del año (retención, cesantías)\n"
            "- **Conceptos de nómina** con sus fórmulas\n\n"
            "Suba el archivo para comenzar el análisis.",
        )
        session.add(msg)
        await session.commit()

        return await _sesion_out(session, sesion)

    @router.get("/sesiones/{sesion_id}", response_model=SesionOut)
    async def obtener_sesion(
        sesion_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        sesion = await session.get(SesionMigracionModel, sesion_id)
        if sesion is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Sesión no encontrada")
        return await _sesion_out(session, sesion)

    # === Subir archivo ===

    @router.post("/sesiones/{sesion_id}/archivo")
    async def subir_archivo(
        sesion_id: UUID,
        file: UploadFile = File(...),
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        sesion = await session.get(SesionMigracionModel, sesion_id)
        if sesion is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Sesión no encontrada")

        content = await file.read()
        if len(content) > 50 * 1024 * 1024:
            raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, "Archivo mayor a 50 MB")

        # Guardar archivo
        ext = os.path.splitext(file.filename or "data.csv")[1]
        safe_name = f"{sesion_id}{ext}"
        dest = os.path.join(UPLOADS_DIR, safe_name)
        with open(dest, "wb") as f:
            f.write(content)

        # Leer como texto
        try:
            texto = content.decode("utf-8")
        except UnicodeDecodeError:
            texto = content.decode("latin-1")

        # Si es Excel, convertir a CSV
        if ext.lower() in (".xlsx", ".xls"):
            try:
                import openpyxl
                wb = openpyxl.load_workbook(io.BytesIO(content), read_only=True)
                ws = wb.active
                buf = io.StringIO()
                writer = csv.writer(buf)
                for row in ws.iter_rows(values_only=True):
                    writer.writerow(row)
                texto = buf.getvalue()
            except Exception as exc:
                raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, f"Error leyendo Excel: {exc}")

        sesion.archivo_nombre = file.filename
        sesion.archivo_ruta = dest
        sesion.paso_actual = "ANALISIS"

        # Guardar mensaje del usuario
        session.add(MensajeMigracionModel(
            id=uuid4(), sesion_id=sesion_id, rol="user",
            contenido=f"[Archivo subido: {file.filename}]",
        ))

        # Analizar con LLM
        llm = await _get_llm(session, tenant_id)
        agente = AgenteMigracion(llm)
        respuesta = await agente.analizar_archivo(texto, file.filename or "datos")

        session.add(MensajeMigracionModel(
            id=uuid4(), sesion_id=sesion_id, rol="assistant",
            contenido=respuesta,
        ))

        sesion.paso_actual = "MAPEO"
        sesion.updated_at = datetime.now(timezone.utc)
        await session.commit()

        return await _sesion_out(session, sesion)

    # === Chat (enviar mensaje) ===

    @router.post("/sesiones/{sesion_id}/mensaje", response_model=SesionOut)
    async def enviar_mensaje(
        sesion_id: UUID,
        body: MensajeIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        sesion = await session.get(SesionMigracionModel, sesion_id)
        if sesion is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Sesión no encontrada")
        if sesion.estado != "ACTIVA":
            raise HTTPException(status.HTTP_409_CONFLICT, "Sesión no está activa")

        # Guardar mensaje del usuario
        session.add(MensajeMigracionModel(
            id=uuid4(), sesion_id=sesion_id, rol="user",
            contenido=body.contenido,
        ))

        # Cargar historial de mensajes
        stmt = select(MensajeMigracionModel).where(
            MensajeMigracionModel.sesion_id == sesion_id,
        ).order_by(MensajeMigracionModel.created_at)
        msgs = (await session.execute(stmt)).scalars().all()
        historial = [{"role": m.rol, "content": m.contenido} for m in msgs]

        # Enviar al LLM
        llm = await _get_llm(session, tenant_id)
        agente = AgenteMigracion(llm)

        # Detectar si el usuario confirma para avanzar paso
        texto_lower = body.contenido.lower().strip()
        if texto_lower in ("sí", "si", "confirmo", "ok", "dale", "procede", "continua", "siguiente"):
            paso_idx = PASOS.index(sesion.paso_actual) if sesion.paso_actual in PASOS else 0
            if paso_idx < len(PASOS) - 1:
                sesion.paso_actual = PASOS[paso_idx + 1]

        respuesta = await agente.confirmar_mapeo(historial, body.contenido)

        session.add(MensajeMigracionModel(
            id=uuid4(), sesion_id=sesion_id, rol="assistant",
            contenido=respuesta,
        ))

        sesion.updated_at = datetime.now(timezone.utc)

        # Si llegó a COMPLETADO, cambiar estado
        if sesion.paso_actual == "COMPLETADO":
            sesion.estado = "COMPLETADA"

        await session.commit()
        return await _sesion_out(session, sesion)

    # === Listar sesiones ===

    @router.get("/sesiones", response_model=list[dict])
    async def listar_sesiones(
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        stmt = select(SesionMigracionModel).where(
            SesionMigracionModel.tenant_id == tenant_id,
        ).order_by(SesionMigracionModel.created_at.desc())
        rows = (await session.execute(stmt)).scalars().all()
        return [{
            "id": str(r.id), "estado": r.estado, "paso_actual": r.paso_actual,
            "archivo_nombre": r.archivo_nombre,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        } for r in rows]

    return router


async def _sesion_out(session: AsyncSession, sesion: SesionMigracionModel) -> SesionOut:
    stmt = select(MensajeMigracionModel).where(
        MensajeMigracionModel.sesion_id == sesion.id,
    ).order_by(MensajeMigracionModel.created_at)
    msgs = (await session.execute(stmt)).scalars().all()
    return SesionOut(
        id=sesion.id,
        estado=sesion.estado,
        paso_actual=sesion.paso_actual,
        archivo_nombre=sesion.archivo_nombre,
        conceptos_detectados=sesion.conceptos_detectados or [],
        resumen=sesion.resumen or {},
        mensajes=[MensajeOut(
            id=m.id, rol=m.rol, contenido=m.contenido,
            created_at=m.created_at.isoformat() if m.created_at else "",
        ) for m in msgs],
    )


get_session_dependency = _get_session
