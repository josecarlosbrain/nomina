"""Router /admin/empresas: gestión de tenants (empresas)."""
from __future__ import annotations

from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Header, status
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from ....core.auth.infrastructure.password_hasher import hash_password
from ....core.tenant.domain.tenant_context import TenantContext


class EmpresaIn(BaseModel):
    nombre: str
    nit: str
    admin_email: str
    admin_password: str
    admin_nombre: str = "Administrador"


class EmpresaOut(BaseModel):
    id: UUID
    nombre: str
    nit: str
    activa: bool
    admin_email: str


class EmpresaUpdateIn(BaseModel):
    nombre: str | None = None
    nit: str | None = None
    activa: bool | None = None


async def _get_session() -> AsyncSession:
    raise NotImplementedError


async def _get_tenant_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    ctx = TenantContext.current()
    if ctx and ctx.tenant_id:
        return ctx.tenant_id
    if x_tenant_id is None:
        raise HTTPException(422, "X-Tenant-Id requerido")
    return UUID(x_tenant_id)


def create_router() -> APIRouter:
    router = APIRouter(tags=["empresas"])

    @router.get("/admin/empresas", response_model=list[EmpresaOut])
    async def listar_empresas(
        session: AsyncSession = Depends(_get_session),
    ):
        rows = (await session.execute(text(
            "SELECT t.id, t.nombre, t.nit, t.activa, "
            "COALESCE((SELECT u.email FROM users u WHERE u.tenant_id = t.id AND u.rol = 'ADMIN' LIMIT 1), '') "
            "FROM tenant t ORDER BY t.nombre"
        ))).all()
        return [EmpresaOut(id=r[0], nombre=r[1], nit=r[2], activa=r[3], admin_email=r[4]) for r in rows]

    @router.post("/admin/empresas", response_model=EmpresaOut, status_code=status.HTTP_201_CREATED)
    async def crear_empresa(
        body: EmpresaIn,
        session: AsyncSession = Depends(_get_session),
    ):
        # Check NIT duplicado
        existing = (await session.execute(
            text("SELECT id FROM tenant WHERE nit = :nit"),
            {"nit": body.nit},
        )).first()
        if existing:
            raise HTTPException(status.HTTP_409_CONFLICT, f"Ya existe una empresa con NIT {body.nit}")

        # Check email duplicado
        email_exists = (await session.execute(
            text("SELECT id FROM users WHERE email = :email"),
            {"email": body.admin_email},
        )).first()
        if email_exists:
            raise HTTPException(status.HTTP_409_CONFLICT, f"El email {body.admin_email} ya está registrado")

        tenant_id = uuid4()
        user_id = uuid4()

        # Crear tenant
        await session.execute(text(
            "INSERT INTO tenant (id, nombre, nit) VALUES (:id, :nombre, :nit)"
        ), {"id": str(tenant_id), "nombre": body.nombre, "nit": body.nit})

        # Crear usuario ADMIN para la empresa
        await session.execute(text(
            "INSERT INTO users (id, tenant_id, email, password_hash, nombre_completo, "
            "rol, activo, failed_login_attempts, created_at) "
            "VALUES (:id, :tid, :email, :ph, :nombre, 'ADMIN', TRUE, 0, now())"
        ), {
            "id": str(user_id),
            "tid": str(tenant_id),
            "email": body.admin_email,
            "ph": hash_password(body.admin_password),
            "nombre": body.admin_nombre,
        })

        await session.commit()
        return EmpresaOut(
            id=tenant_id, nombre=body.nombre, nit=body.nit,
            activa=True, admin_email=body.admin_email,
        )

    @router.patch("/admin/empresas/{empresa_id}", response_model=EmpresaOut)
    async def actualizar_empresa(
        empresa_id: UUID,
        body: EmpresaUpdateIn,
        session: AsyncSession = Depends(_get_session),
    ):
        updates = []
        params: dict = {"id": str(empresa_id)}
        if body.nombre is not None:
            updates.append("nombre = :nombre")
            params["nombre"] = body.nombre
        if body.nit is not None:
            updates.append("nit = :nit")
            params["nit"] = body.nit
        if body.activa is not None:
            updates.append("activa = :activa")
            params["activa"] = body.activa
        if not updates:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Sin campos para actualizar")

        await session.execute(
            text(f"UPDATE tenant SET {', '.join(updates)} WHERE id = :id"),
            params,
        )
        await session.commit()

        row = (await session.execute(text(
            "SELECT t.id, t.nombre, t.nit, t.activa, "
            "COALESCE((SELECT u.email FROM users u WHERE u.tenant_id = t.id AND u.rol = 'ADMIN' LIMIT 1), '') "
            "FROM tenant t WHERE t.id = :id"
        ), {"id": str(empresa_id)})).first()
        if not row:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Empresa no encontrada")
        return EmpresaOut(id=row[0], nombre=row[1], nit=row[2], activa=row[3], admin_email=row[4])

    @router.delete("/admin/empresas/{empresa_id}", status_code=status.HTTP_204_NO_CONTENT)
    async def desactivar_empresa(
        empresa_id: UUID,
        session: AsyncSession = Depends(_get_session),
    ):
        await session.execute(
            text("UPDATE tenant SET activa = false WHERE id = :id"),
            {"id": str(empresa_id)},
        )
        await session.commit()

    return router


get_session_dependency = _get_session
