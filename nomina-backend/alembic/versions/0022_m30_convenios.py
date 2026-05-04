"""M30 — Convenios: servicios con descuento en nómina.

Revision ID: 0022_m30_convenios
Revises: 0021_add_missing_indexes
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

revision = "0022_m30_convenios"
down_revision = "0021_add_missing_indexes"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "convenio",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("nombre", sa.String(200), nullable=False),
        sa.Column("proveedor", sa.String(200), nullable=False),
        sa.Column("descripcion", sa.String(500), nullable=False, server_default=""),
        sa.Column("valor_cuota", sa.NUMERIC(18, 2), nullable=False),
        sa.Column("periodicidad", sa.String(20), nullable=False, server_default="MENSUAL"),
        sa.Column("estado", sa.String(20), nullable=False, server_default="ACTIVO"),
        sa.Column("fecha_creacion", sa.Date, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("valor_cuota > 0", name="ck_convenio_cuota"),
        sa.CheckConstraint("estado IN ('ACTIVO','SUSPENDIDO','INACTIVO')", name="ck_convenio_estado"),
    )
    op.create_index("ix_convenio_tenant", "convenio", ["tenant_id"])

    op.create_table(
        "suscripcion_convenio",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("convenio_id", UUID(as_uuid=True), nullable=False),
        sa.Column("vinculacion_id", UUID(as_uuid=True), nullable=False),
        sa.Column("estado", sa.String(20), nullable=False, server_default="ACTIVA"),
        sa.Column("fecha_inicio", sa.Date, nullable=False),
        sa.Column("fecha_fin", sa.Date, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("estado IN ('ACTIVA','SUSPENDIDA','CANCELADA')", name="ck_suscripcion_estado"),
        sa.ForeignKeyConstraint(["convenio_id"], ["convenio.id"], name="fk_suscripcion_convenio"),
    )
    op.create_index("ix_suscripcion_tenant_convenio", "suscripcion_convenio", ["tenant_id", "convenio_id"])
    op.create_index("ix_suscripcion_tenant_vinc", "suscripcion_convenio", ["tenant_id", "vinculacion_id"])

    # RLS
    for table in ("convenio", "suscripcion_convenio"):
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
        op.execute(
            f"CREATE POLICY rls_{table} ON {table} "
            f"USING (tenant_id = current_setting('app.tenant_id')::uuid)"
        )


def downgrade() -> None:
    op.drop_table("suscripcion_convenio")
    op.drop_table("convenio")
