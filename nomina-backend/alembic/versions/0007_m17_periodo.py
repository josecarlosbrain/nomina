"""M17 periodo con RLS y máquina de estados a nivel DB."""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision = "0007_m17"
down_revision = "0006_m05"
branch_labels = None
depends_on = None

TENANT_FILTER = "tenant_id::text = current_setting('app.tenant_id', true)"


def upgrade() -> None:
    op.create_table(
        "periodo",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("tipo_nomina_id", UUID(as_uuid=True), nullable=False),
        sa.Column("tipo", sa.String(15), nullable=False),
        sa.Column("fecha_inicio", sa.Date, nullable=False),
        sa.Column("fecha_fin", sa.Date, nullable=False),
        sa.Column("estado", sa.String(15), nullable=False, server_default="ABIERTO"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint(
            "tenant_id", "tipo_nomina_id", "fecha_inicio", "fecha_fin",
            name="uq_periodo_tenant_tipo_rango",
        ),
        sa.CheckConstraint("fecha_fin >= fecha_inicio", name="ck_periodo_fechas"),
        sa.CheckConstraint("tipo IN ('MENSUAL','QUINCENAL')", name="ck_periodo_tipo"),
        sa.CheckConstraint(
            "estado IN ('ABIERTO','PRE_NOMINA','APROBADO','CERRADO')",
            name="ck_periodo_estado",
        ),
    )
    op.execute("ALTER TABLE periodo ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE periodo FORCE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY periodo_tenant_isolation ON periodo "
        f"USING ({TENANT_FILTER}) WITH CHECK ({TENANT_FILTER})"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON periodo TO nomina_app")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS periodo CASCADE")
