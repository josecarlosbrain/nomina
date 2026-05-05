"""G3S1 — Integraciones (workflow, notificaciones).

Tables: workflow_definicion, workflow_instancia, notificacion.
RLS on all tables.

Revision ID: 0031_g3s1_integraciones
Revises: 0030_g2s3_planta_cargos
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB, UUID

revision = "0031_g3s1_integraciones"
down_revision = "0030_g2s3_planta_cargos"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("workflow_definicion",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("nombre", sa.String(200), nullable=False),
        sa.Column("entidad_tipo", sa.String(50), nullable=False),
        sa.Column("estados", JSONB, nullable=False),
        sa.Column("transiciones", JSONB, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_wf_def_tenant", "workflow_definicion", ["tenant_id"])

    op.create_table("workflow_instancia",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("definicion_id", UUID(as_uuid=True), nullable=False),
        sa.Column("entidad_tipo", sa.String(50), nullable=False),
        sa.Column("entidad_id", UUID(as_uuid=True), nullable=False),
        sa.Column("estado_actual", sa.String(50), nullable=False),
        sa.Column("historial", JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_wf_inst_entidad", "workflow_instancia", ["entidad_tipo", "entidad_id"])

    op.create_table("notificacion",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("destinatario_id", UUID(as_uuid=True), nullable=False),
        sa.Column("tipo", sa.String(30), nullable=False),
        sa.Column("mensaje", sa.Text, nullable=False),
        sa.Column("referencia", sa.String(200), nullable=True),
        sa.Column("leida", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_notif_destinatario", "notificacion", ["tenant_id", "destinatario_id"])
    op.create_index("ix_notif_leida", "notificacion", ["tenant_id", "destinatario_id", "leida"])

    for tbl in ["workflow_definicion", "workflow_instancia", "notificacion"]:
        op.execute(f"ALTER TABLE {tbl} ENABLE ROW LEVEL SECURITY")
        op.execute(f"CREATE POLICY tenant_isolation_{tbl} ON {tbl} USING (tenant_id = current_setting('app.current_tenant_id')::uuid)")

def downgrade() -> None:
    for tbl in ["notificacion", "workflow_instancia", "workflow_definicion"]:
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation_{tbl} ON {tbl}")
        op.drop_table(tbl)
