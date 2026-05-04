"""E2E del bootstrap productivo: registro directo en DB, login, refresh,
acceso autenticado a endpoints protegidos por TenantMiddleware (RLS real).
"""
from __future__ import annotations

import os
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from nomina.bootstrap import app as build_app
from nomina.core.auth.domain.entities import User
from nomina.core.auth.domain.value_objects import Role
from nomina.core.auth.infrastructure.password_hasher import hash_password
from nomina.core.auth.infrastructure.user_repository import UserRepository

pytestmark = pytest.mark.integration

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+asyncpg://nomina:nomina@localhost:5432/nomina"
)


@pytest.fixture
async def app_and_engine():
    os.environ["DATABASE_URL"] = DATABASE_URL
    fastapi_app = build_app()
    eng = create_async_engine(DATABASE_URL, future=True)
    sf = async_sessionmaker(eng, expire_on_commit=False)
    yield fastapi_app, sf
    await eng.dispose()


@pytest.fixture
async def client(app_and_engine):
    fastapi_app, _ = app_and_engine
    transport = ASGITransport(app=fastapi_app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def user_credentials(app_and_engine):
    """Crea un usuario en la DB y devuelve email/password."""
    _, sf = app_and_engine
    email = f"test-{uuid4().hex[:8]}@nomina.local"
    password = "Tr0ub4dor&3xx!"
    tenant_id = uuid4()
    async with sf() as s:
        await s.execute(text(f"SET LOCAL app.tenant_id = '{tenant_id}'"))
        repo = UserRepository(s)
        user = User.new(
            email=email,
            password_hash=hash_password(password),
            nombre="Test User",
            rol=Role.JEFE_NOMINA,
            tenant_id=tenant_id,
        )
        await repo.save(user)
        await s.commit()
    return {"email": email, "password": password, "tenant_id": tenant_id}


async def test_health_no_requires_auth(client):
    r = await client.get("/health")
    assert r.status_code == 200


async def test_protected_endpoint_sin_token_devuelve_401(client):
    r = await client.get("/api/v1/periodos/00000000-0000-0000-0000-000000000000")
    assert r.status_code == 401


async def test_login_y_acceso_protegido(client, user_credentials):
    # Login
    r = await client.post(
        "/api/v1/auth/login",
        json={"email": user_credentials["email"], "password": user_credentials["password"]},
    )
    assert r.status_code == 200, r.text
    tokens = r.json()
    assert tokens["token_type"] == "bearer"
    access = tokens["access_token"]

    # Acceso autenticado: crear período (el JWT trae tenant_id → RLS activa)
    headers = {"Authorization": f"Bearer {access}"}
    r = await client.post(
        "/api/v1/periodos",
        headers=headers,
        json={
            "tipo_nomina_id": str(uuid4()),
            "tipo": "MENSUAL",
            "fecha_inicio": "2026-08-01",
            "fecha_fin": "2026-08-31",
        },
    )
    assert r.status_code == 201, r.text
    assert r.json()["estado"] == "ABIERTO"


async def test_login_password_incorrecto_401(client, user_credentials):
    r = await client.post(
        "/api/v1/auth/login",
        json={"email": user_credentials["email"], "password": "WRONG"},
    )
    assert r.status_code == 401


async def test_refresh_rota_token(client, user_credentials):
    r = await client.post(
        "/api/v1/auth/login",
        json={"email": user_credentials["email"], "password": user_credentials["password"]},
    )
    refresh = r.json()["refresh_token"]

    r = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert r.status_code == 200, r.text
    new_refresh = r.json()["refresh_token"]
    assert new_refresh != refresh

    # Re-uso del token original debe fallar (BR-AUTH-03)
    r = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert r.status_code == 401
