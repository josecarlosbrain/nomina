"""G1S2 — Situaciones Administrativas.

New table: situacion_administrativa.
RLS policy applied.

Revision ID: 0024_g1s2_situaciones_admin
Revises: 0023_g1s1_hoja_vida_expediente
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

revision = "0024_g1s2_situaciones_admin"
down_revision = "0023_g1s1_hoja_vida_expediente"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "situacion_administrativa",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("vinculacion_id", UUID(as_uuid=True), sa.ForeignKey("vinculacion.id"), nullable=False),
        sa.Column("tipo", sa.String(30), nullable=False),
        sa.Column("fecha_inicio", sa.Date, nullable=False),
        sa.Column("fecha_fin", sa.Date, nullable=True),
        sa.Column("acto_administrativo", sa.String(200), nullable=True),
        sa.Column("motivo", sa.Text, nullable=True),
        sa.Column("decreto_ref", sa.String(100), nullable=True),
        sa.Column("estado", sa.String(20), nullable=False, server_default="solicitada"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_index("ix_sit_admin_tenant_vinc", "situacion_administrativa", ["tenant_id", "vinculacion_id"])
    op.create_index("ix_sit_admin_estado", "situacion_administrativa", ["tenant_id", "estado"])
    op.create_index("ix_sit_admin_tipo", "situacion_administrativa", ["tenant_id", "tipo"])
    op.create_index("ix_sit_admin_fecha", "situacion_administrativa", ["tenant_id", "fecha_inicio", "fecha_fin"])

    op.execute("ALTER TABLE situacion_administrativa ENABLE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY tenant_isolation_situacion_administrativa ON situacion_administrativa "
        "USING (tenant_id = current_setting('app.current_tenant_id')::uuid)"
    )


def downgrade() -> None:
    op.execute("DROP POLICY IF EXISTS tenant_isolation_situacion_administrativa ON situacion_administrativa")
    op.drop_table("situacion_administrativa")
