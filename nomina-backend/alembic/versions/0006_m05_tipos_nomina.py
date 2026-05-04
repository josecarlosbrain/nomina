"""M05 tipos_nomina + pensionado con RLS."""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision = "0006_m05"
down_revision = "0005_m03"
branch_labels = None
depends_on = None

TENANT_FILTER = "tenant_id::text = current_setting('app.tenant_id', true)"


def _rls(table):
    op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
    op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY {table}_tenant_isolation ON {table} "
        f"USING ({TENANT_FILTER}) WITH CHECK ({TENANT_FILTER})"
    )


def upgrade() -> None:
    op.create_table(
        "tipo_nomina",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("codigo", sa.String(30), nullable=False),
        sa.Column("nombre", sa.String(100), nullable=False),
        sa.Column("periodicidad", sa.String(15), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("tenant_id", "codigo", name="uq_tipo_nomina_codigo"),
        sa.CheckConstraint(
            "codigo IN ('EMPLEADO_PUBLICO','TRABAJADOR_OFICIAL','PENSIONADO','APRENDIZ_SENA','SUPERNUMERARIO')",
            name="ck_tipo_nomina_codigo",
        ),
        sa.CheckConstraint(
            "periodicidad IN ('MENSUAL','QUINCENAL')", name="ck_tipo_nomina_period"
        ),
    )
    _rls("tipo_nomina")

    op.create_table(
        "pensionado",
        sa.Column("vinculacion_id", UUID(as_uuid=True), sa.ForeignKey("vinculacion.id"), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("regimen", sa.String(20), nullable=False),
        sa.Column("fecha_reconocimiento", sa.Date, nullable=False),
        sa.Column("mesada", sa.Numeric(15, 2), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint(
            "regimen IN ('RPM','RAIS','REGIMEN_ESPECIAL')", name="ck_pensionado_regimen"
        ),
        sa.CheckConstraint("mesada > 0", name="ck_pensionado_mesada"),
    )
    _rls("pensionado")

    op.execute("GRANT SELECT, INSERT, UPDATE ON tipo_nomina, pensionado TO nomina_app")


def downgrade() -> None:
    for t in ("pensionado", "tipo_nomina"):
        op.execute(f"DROP TABLE IF EXISTS {t} CASCADE")
