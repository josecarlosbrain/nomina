"""Tabla de tenants (empresas) para gestión multi-tenant."""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision = "0032_tenants"
down_revision = "0031_g3s1_integraciones"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "tenant",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("nombre", sa.String(200), nullable=False),
        sa.Column("nit", sa.String(50), nullable=False),
        sa.Column("activa", sa.Boolean, nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("uq_tenant_nit", "tenant", ["nit"], unique=True)

    # Seed default tenant
    op.execute(
        "INSERT INTO tenant (id, nombre, nit) "
        "VALUES ('00000000-0000-0000-0000-000000000001', 'Empresa Demo', '000000000-0') "
        "ON CONFLICT DO NOTHING"
    )


def downgrade() -> None:
    op.drop_table("tenant")
