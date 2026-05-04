"""M01 vertical slice — integración Repo + Router + AsyncSession sobre SQLite.

Valida el stack completo (ORM → AsyncSession → Repository → FastAPI router)
usando aiosqlite en memoria. PgUUID/JSONB se compilan a tipos SQLite vía
``@compiles`` para permitir ``create_all`` sobre SQLite.

NOTA: los tests RLS reales se ejecutan contra Postgres con marker ``integration``.
Este test valida únicamente el wiring Python/SQLAlchemy/FastAPI.
"""
from __future__ import annotations

from datetime import date
from uuid import uuid4

import pytest
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.ext.compiler import compiles

try:  # opcional: si no hay httpx/aiosqlite se marca skip
    import aiosqlite  # noqa: F401
    from httpx import ASGITransport, AsyncClient
except ImportError:  # pragma: no cover
    pytest.skip("aiosqlite/httpx no instalados", allow_module_level=True)

from fastapi import FastAPI

from nomina.modules.m01_maestros.api.router import (
    create_router,
    get_session_dependency,
)
from nomina.modules.m01_maestros.infrastructure.orm_models import EmpleadoPersonaModel
from nomina.shared.database import Base


# --- Compilación cross-db para SQLite ---

@compiles(PgUUID, "sqlite")
def _pg_uuid_sqlite(element, compiler, **kw):  # pragma: no cover
    return "CHAR(36)"


@compiles(JSONB, "sqlite")
def _jsonb_sqlite(element, compiler, **kw):  # pragma: no cover
    return "TEXT"


@pytest.fixture
async def engine():
    eng = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        future=True,
        poolclass=StaticPool,
        connect_args={"check_same_thread": False},
    )
    # Crear SOLO la tabla que este test usa, para evitar tocar gist/EXCLUDE, etc.
    async with eng.begin() as conn:
        await conn.run_sync(
            lambda sync_conn: EmpleadoPersonaModel.__table__.create(sync_conn)
        )
    yield eng
    await eng.dispose()


@pytest.fixture
async def session_factory(engine):
    return async_sessionmaker(engine, expire_on_commit=False)


@pytest.fixture
async def client(session_factory):
    app = FastAPI()
    app.include_router(create_router())

    async def _session_override():
        async with session_factory() as s:
            yield s

    app.dependency_overrides[get_session_dependency] = _session_override

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


TENANT_A = str(uuid4())
TENANT_B = str(uuid4())
HEADERS_A = {"X-Tenant-Id": TENANT_A}
HEADERS_B = {"X-Tenant-Id": TENANT_B}


def _body(cedula="12345678", nombres="Ana"):
    return {
        "cedula": cedula,
        "tipo_documento": "CC",
        "nombres": nombres,
        "apellidos": "Pérez",
        "fecha_nacimiento": "1990-05-10",
        "genero": "F",
    }


async def test_crear_y_obtener_persona(client):
    r = await client.post("/maestros/personas", json=_body(), headers=HEADERS_A)
    assert r.status_code == 201, r.text
    persona = r.json()
    assert persona["cedula"] == "12345678"
    pid = persona["id"]

    r2 = await client.get(f"/maestros/personas/{pid}", headers=HEADERS_A)
    assert r2.status_code == 200
    assert r2.json()["nombres"] == "Ana"


async def test_listar_personas(client):
    await client.post("/maestros/personas", json=_body("11111111"), headers=HEADERS_A)
    await client.post("/maestros/personas", json=_body("22222222", "Beto"), headers=HEADERS_A)
    r = await client.get("/maestros/personas", headers=HEADERS_A)
    assert r.status_code == 200
    assert len(r.json()) == 2


async def test_cedula_duplicada_devuelve_409(client):
    await client.post("/maestros/personas", json=_body("33333333"), headers=HEADERS_A)
    r = await client.post("/maestros/personas", json=_body("33333333"), headers=HEADERS_A)
    assert r.status_code == 409


async def test_cedula_invalida_devuelve_422(client):
    r = await client.post(
        "/maestros/personas",
        json=_body(cedula="ABC"),  # CC no-numérica
        headers=HEADERS_A,
    )
    assert r.status_code == 422


async def test_aislamiento_por_tenant(client):
    r = await client.post("/maestros/personas", json=_body("99999999"), headers=HEADERS_A)
    pid = r.json()["id"]
    # Tenant B no debe ver a la persona del tenant A
    r2 = await client.get(f"/maestros/personas/{pid}", headers=HEADERS_B)
    assert r2.status_code == 404
    r3 = await client.get("/maestros/personas", headers=HEADERS_B)
    assert r3.status_code == 200 and r3.json() == []


async def test_tenant_header_requerido(client):
    r = await client.get("/maestros/personas")
    assert r.status_code == 422  # header faltante
