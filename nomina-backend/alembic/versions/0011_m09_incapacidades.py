"""M09 incapacidades y tramos de liquidación."""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import NUMERIC, UUID

revision = "0011_m09"
down_revision = "0010_m08"
branch_labels = None
depends_on = None

TF = "tenant_id::text = current_setting('app.tenant_id', true)"


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")

    op.create_table(
        "incapacidad",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("vinculacion_id", UUID(as_uuid=True), nullable=False),
        sa.Column("tipo", sa.String(25), nullable=False),
        sa.Column("fecha_inicio", sa.Date, nullable=False),
        sa.Column("fecha_fin", sa.Date, nullable=False),
        sa.Column("ibc", NUMERIC(18, 2), nullable=False),
        sa.Column("origen_soporte", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("fecha_fin >= fecha_inicio", name="ck_inc_fechas"),
        sa.CheckConstraint("ibc > 0", name="ck_inc_ibc_pos"),
        sa.CheckConstraint(
            "tipo IN ('ENFERMEDAD_GENERAL','ACCIDENTE_TRABAJO','ENFERMEDAD_LABORAL',"
            "'LICENCIA_MATERNIDAD','LICENCIA_PATERNIDAD')",
            name="ck_inc_tipo",
        ),
    )
    op.execute(
        "ALTER TABLE incapacidad ADD CONSTRAINT ex_inc_no_overlap "
        "EXCLUDE USING gist ("
        "  tenant_id WITH =, vinculacion_id WITH =, "
        "  daterange(fecha_inicio, fecha_fin, '[]') WITH &&"
        ")"
    )

    op.create_table(
        "tramo_liquidacion_incapacidad",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("incapacidad_id", UUID(as_uuid=True), sa.ForeignKey("incapacidad.id"), nullable=False),
        sa.Column("desde_dia", sa.Integer, nullable=False),
        sa.Column("hasta_dia", sa.Integer, nullable=False),
        sa.Column("dias", sa.Integer, nullable=False),
        sa.Column("tarifa", NUMERIC(5, 4), nullable=False),
        sa.Column("origen", sa.String(20), nullable=False),
        sa.Column("valor", NUMERIC(18, 2), nullable=False),
        sa.CheckConstraint("hasta_dia >= desde_dia", name="ck_tramo_rango"),
        sa.CheckConstraint("tarifa > 0 AND tarifa <= 1", name="ck_tramo_tarifa"),
        sa.CheckConstraint(
            "origen IN ('EMPLEADOR','EPS','ARL','FONDO_PENSION')",
            name="ck_tramo_origen",
        ),
    )

    for t in ("incapacidad", "tramo_liquidacion_incapacidad"):
        op.execute(f"ALTER TABLE {t} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {t} FORCE ROW LEVEL SECURITY")
        op.execute(f"CREATE POLICY {t}_iso ON {t} USING ({TF}) WITH CHECK ({TF})")
        op.execute(f"GRANT SELECT, INSERT, UPDATE ON {t} TO nomina_app")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS tramo_liquidacion_incapacidad CASCADE")
    op.execute("DROP TABLE IF EXISTS incapacidad CASCADE")
