"""M04 historia laboral: segmento_historia con RLS + exclusión de solapamientos.

Usa btree_gist para EXCLUDE USING gist que garantiza que ningún segmento se solape
dentro del mismo (tenant_id, vinculacion_id).
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision = "0004_m04"
down_revision = "0003_m02"
branch_labels = None
depends_on = None

TENANT_FILTER = "tenant_id::text = current_setting('app.tenant_id', true)"


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")

    op.create_table(
        "segmento_historia",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("vinculacion_id", UUID(as_uuid=True), sa.ForeignKey("vinculacion.id"), nullable=False),
        sa.Column("tipo", sa.String(30), nullable=False),
        sa.Column("fecha_inicio", sa.Date, nullable=False),
        sa.Column("fecha_fin", sa.Date, nullable=True),
        sa.Column("observacion", sa.String(500), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint(
            "fecha_fin IS NULL OR fecha_fin >= fecha_inicio",
            name="ck_segh_fechas",
        ),
    )
    op.create_index("ix_segh_tenant_vinc", "segmento_historia", ["tenant_id", "vinculacion_id"])
    op.create_index("ix_segh_fecha", "segmento_historia", ["tenant_id", "vinculacion_id", "fecha_inicio"])

    # Exclusión de solapamientos por (tenant_id, vinculacion_id) sobre el rango
    # [fecha_inicio, coalesce(fecha_fin, 'infinity')]
    op.execute(
        """
        ALTER TABLE segmento_historia ADD CONSTRAINT no_overlap_segmentos
        EXCLUDE USING gist (
            tenant_id WITH =,
            vinculacion_id WITH =,
            daterange(fecha_inicio, COALESCE(fecha_fin, 'infinity'::date), '[]') WITH &&
        )
        """
    )

    op.execute("ALTER TABLE segmento_historia ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE segmento_historia FORCE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY segh_tenant_isolation ON segmento_historia "
        f"USING ({TENANT_FILTER}) WITH CHECK ({TENANT_FILTER})"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON segmento_historia TO nomina_app")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS segmento_historia CASCADE")
