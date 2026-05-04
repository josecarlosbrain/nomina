"""M03 encargos: encargo con RLS y EXCLUDE gist para no solapar vigentes/finalizados."""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision = "0005_m03"
down_revision = "0004_m04"
branch_labels = None
depends_on = None

TENANT_FILTER = "tenant_id::text = current_setting('app.tenant_id', true)"


def upgrade() -> None:
    op.create_table(
        "encargo",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("vinculacion_id", UUID(as_uuid=True), sa.ForeignKey("vinculacion.id"), nullable=False),
        sa.Column("cargo_titular_id", UUID(as_uuid=True), sa.ForeignKey("cargo.id"), nullable=False),
        sa.Column("cargo_encargo_id", UUID(as_uuid=True), sa.ForeignKey("cargo.id"), nullable=False),
        sa.Column("fecha_inicio", sa.Date, nullable=False),
        sa.Column("fecha_fin", sa.Date, nullable=False),
        sa.Column("acto_administrativo", sa.String(200), nullable=False),
        sa.Column("estado", sa.String(15), nullable=False, server_default="VIGENTE"),
        sa.Column("motivo_revocacion", sa.String(500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("fecha_fin >= fecha_inicio", name="ck_encargo_fechas"),
        sa.CheckConstraint(
            "estado IN ('VIGENTE','FINALIZADO','REVOCADO')", name="ck_encargo_estado"
        ),
    )
    op.create_index("ix_encargo_tenant_vinc", "encargo", ["tenant_id", "vinculacion_id"])
    op.create_index("ix_encargo_estado", "encargo", ["tenant_id", "estado"])

    # Exclusión: no solapar encargos no-revocados de la misma vinculación
    op.execute(
        """
        ALTER TABLE encargo ADD CONSTRAINT no_overlap_encargos
        EXCLUDE USING gist (
            tenant_id WITH =,
            vinculacion_id WITH =,
            daterange(fecha_inicio, fecha_fin, '[]') WITH &&
        ) WHERE (estado <> 'REVOCADO')
        """
    )

    op.execute("ALTER TABLE encargo ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE encargo FORCE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY encargo_tenant_isolation ON encargo "
        f"USING ({TENANT_FILTER}) WITH CHECK ({TENANT_FILTER})"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON encargo TO nomina_app")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS encargo CASCADE")
