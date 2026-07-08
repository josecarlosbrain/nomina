"""Seed inicial: crea un tenant por defecto y un usuario SUPER_ADMIN.

Uso:
    cd nomina-backend
    alembic upgrade head
    python -m scripts.seed_admin

Credenciales por defecto (sobreescribibles vía env):
    SEED_ADMIN_EMAIL     (default: admin@nomina.local)
    SEED_ADMIN_PASSWORD  (default: Admin123!)
    SEED_ADMIN_NOMBRE    (default: Super Admin)
    DATABASE_URL         (default: postgresql+asyncpg://nomina:nomina@localhost:5432/nomina)
"""
from __future__ import annotations

import asyncio
import os
from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from nomina.core.auth.infrastructure.password_hasher import hash_password

# Tenant fijo para entorno de desarrollo
DEFAULT_TENANT_ID = UUID("00000000-0000-0000-0000-000000000001")


async def main() -> None:
    email = os.environ.get("SEED_ADMIN_EMAIL", "admin@nomina.local")
    password = os.environ.get("SEED_ADMIN_PASSWORD", "Admin123!")
    nombre = os.environ.get("SEED_ADMIN_NOMBRE", "Super Admin")
    db_url = os.environ.get(
        "DATABASE_URL",
        "postgresql+asyncpg://nomina:nomina@localhost:5432/nomina",
    )

    engine = create_async_engine(db_url, echo=False)
    async with engine.begin() as conn:
        # Check / update existing user
        existing = await conn.execute(
            text("SELECT id, tenant_id FROM users WHERE email = :email"),
            {"email": email},
        )
        row = existing.first()
        if row:
            if row[1] is None:
                # Assign default tenant to existing SUPER_ADMIN
                await conn.execute(
                    text("UPDATE users SET tenant_id = :tid WHERE id = :uid"),
                    {"tid": DEFAULT_TENANT_ID, "uid": row[0]},
                )
                print(f"[~] Tenant asignado a usuario existente: {email} -> {DEFAULT_TENANT_ID}")
            else:
                print(f"[=] Usuario ya existe con tenant: {email} (id={row[0]})")
            await engine.dispose()
            return

        await conn.execute(
            text(
                """
                INSERT INTO users (
                    id, tenant_id, email, password_hash, nombre_completo,
                    rol, activo, failed_login_attempts, created_at
                ) VALUES (
                    :id, :tid, :email, :ph, :nombre,
                    'SUPER_ADMIN', TRUE, 0, :created
                )
                """
            ),
            {
                "id": uuid4(),
                "tid": DEFAULT_TENANT_ID,
                "email": email,
                "ph": hash_password(password),
                "nombre": nombre,
                "created": datetime.now(timezone.utc),
            },
        )
        print(f"[+] Usuario SUPER_ADMIN creado: {email} / {password} (tenant: {DEFAULT_TENANT_ID})")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
