"""Seed inicial: crea un usuario SUPER_ADMIN para poder entrar a la aplicación.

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
from uuid import uuid4

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from nomina.core.auth.infrastructure.password_hasher import hash_password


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
        existing = await conn.execute(
            text("SELECT id FROM users WHERE email = :email AND tenant_id IS NULL"),
            {"email": email},
        )
        row = existing.first()
        if row:
            print(f"[=] Usuario ya existe: {email} (id={row[0]})")
            return

        await conn.execute(
            text(
                """
                INSERT INTO users (
                    id, tenant_id, email, password_hash, nombre_completo,
                    rol, activo, failed_login_attempts, created_at
                ) VALUES (
                    :id, NULL, :email, :ph, :nombre,
                    'SUPER_ADMIN', TRUE, 0, :created
                )
                """
            ),
            {
                "id": uuid4(),
                "email": email,
                "ph": hash_password(password),
                "nombre": nombre,
                "created": datetime.now(timezone.utc),
            },
        )
        print(f"[+] Usuario SUPER_ADMIN creado: {email} / {password}")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
