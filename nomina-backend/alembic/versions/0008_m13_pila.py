"""M13 PILA: planilla y líneas."""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import NUMERIC, UUID

revision = "0008_m13"
down_revision = "0007_m17"
branch_labels = None
depends_on = None

TF = "tenant_id::text = current_setting('app.tenant_id', true)"


def upgrade() -> None:
    op.create_table(
        "planilla_pila",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("periodo_id", UUID(as_uuid=True), nullable=False),
        sa.Column("tipo_planilla", sa.String(2), nullable=False),
        sa.Column("total_aportes", NUMERIC(18, 2), nullable=False, server_default="0"),
        sa.Column("estado", sa.String(15), nullable=False, server_default="BORRADOR"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("tipo_planilla IN ('E','N','S','Y','A')", name="ck_pila_tipo"),
        sa.CheckConstraint("estado IN ('BORRADOR','GENERADA','PAGADA')", name="ck_pila_estado"),
        sa.UniqueConstraint("tenant_id", "periodo_id", "tipo_planilla", name="uq_pila_periodo_tipo"),
    )
    op.create_table(
        "linea_pila",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("planilla_id", UUID(as_uuid=True), sa.ForeignKey("planilla_pila.id"), nullable=False),
        sa.Column("vinculacion_id", UUID(as_uuid=True), nullable=False),
        sa.Column("tipo_cotizante", sa.String(2), nullable=False),
        sa.Column("novedad", sa.String(5), nullable=True),
        sa.Column("ibc", NUMERIC(18, 2), nullable=False),
        sa.Column("salud_empleado", NUMERIC(18, 2), nullable=False, server_default="0"),
        sa.Column("salud_empleador", NUMERIC(18, 2), nullable=False, server_default="0"),
        sa.Column("pension_empleado", NUMERIC(18, 2), nullable=False, server_default="0"),
        sa.Column("pension_empleador", NUMERIC(18, 2), nullable=False, server_default="0"),
        sa.Column("arl", NUMERIC(18, 2), nullable=False, server_default="0"),
        sa.Column("sena", NUMERIC(18, 2), nullable=False, server_default="0"),
        sa.Column("icbf", NUMERIC(18, 2), nullable=False, server_default="0"),
        sa.Column("ccf", NUMERIC(18, 2), nullable=False, server_default="0"),
    )
    for t in ("planilla_pila", "linea_pila"):
        op.execute(f"ALTER TABLE {t} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {t} FORCE ROW LEVEL SECURITY")
        op.execute(
            f"CREATE POLICY {t}_iso ON {t} USING ({TF}) WITH CHECK ({TF})"
        )
        op.execute(f"GRANT SELECT, INSERT, UPDATE ON {t} TO nomina_app")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS linea_pila CASCADE")
    op.execute("DROP TABLE IF EXISTS planilla_pila CASCADE")
