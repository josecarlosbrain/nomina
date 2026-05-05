"""G2S3 — Planta de Cargos (grado_salarial, clasificacion_empleo, nomenclatura_dafp).

Revision ID: 0030_g2s3_planta_cargos
Revises: 0029_g2s2_organigrama
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

revision = "0030_g2s3_planta_cargos"
down_revision = "0029_g2s2_organigrama"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("grado_salarial",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("nivel", sa.String(30), nullable=False),
        sa.Column("grado", sa.String(10), nullable=False),
        sa.Column("denominacion", sa.String(200), nullable=False),
        sa.Column("asignacion_basica", sa.Numeric(14, 2), nullable=False),
        sa.Column("vigencia_desde", sa.Date, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_grado_tenant", "grado_salarial", ["tenant_id"])

    op.create_table("clasificacion_empleo",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("codigo", sa.String(30), nullable=False),
        sa.Column("nombre", sa.String(100), nullable=False),
        sa.Column("naturaleza", sa.String(30), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table("nomenclatura_dafp",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("codigo", sa.String(20), nullable=False),
        sa.Column("denominacion", sa.String(200), nullable=False),
        sa.Column("nivel", sa.String(30), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    for tbl in ["grado_salarial", "clasificacion_empleo", "nomenclatura_dafp"]:
        op.execute(f"ALTER TABLE {tbl} ENABLE ROW LEVEL SECURITY")
        op.execute(f"CREATE POLICY tenant_isolation_{tbl} ON {tbl} USING (tenant_id = current_setting('app.current_tenant_id')::uuid)")

def downgrade() -> None:
    for tbl in ["nomenclatura_dafp", "clasificacion_empleo", "grado_salarial"]:
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation_{tbl} ON {tbl}")
        op.drop_table(tbl)
