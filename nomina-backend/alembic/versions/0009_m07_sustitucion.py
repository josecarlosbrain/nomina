"""M07 sustitución pensional: beneficiarios y asignaciones."""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import NUMERIC, UUID

revision = "0009_m07"
down_revision = "0008_m13"
branch_labels = None
depends_on = None

TF = "tenant_id::text = current_setting('app.tenant_id', true)"


def upgrade() -> None:
    op.create_table(
        "beneficiario_sustitucion",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("pensionado_id", UUID(as_uuid=True), nullable=False),
        sa.Column("nombre", sa.String(255), nullable=False),
        sa.Column("tipo", sa.String(25), nullable=False),
        sa.Column("fecha_nacimiento", sa.Date, nullable=False),
        sa.Column("convivencia_anios", sa.Integer, nullable=False, server_default="0"),
        sa.Column("tiempo_convivencia_dias", sa.Integer, nullable=False, server_default="0"),
        sa.Column("estudiando", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("invalidez", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("vigente", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.CheckConstraint(
            "tipo IN ('CONYUGE','COMPANERO_PERMANENTE','HIJO','PADRE','HERMANO_INVALIDO')",
            name="ck_ben_tipo",
        ),
    )
    op.create_table(
        "asignacion_sustitucion",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("pensionado_id", UUID(as_uuid=True), nullable=False),
        sa.Column(
            "beneficiario_id", UUID(as_uuid=True),
            sa.ForeignKey("beneficiario_sustitucion.id"), nullable=False,
        ),
        sa.Column("periodo_id", UUID(as_uuid=True), nullable=False),
        sa.Column("mesada_base", NUMERIC(18, 2), nullable=False),
        sa.Column("proporcion", NUMERIC(10, 8), nullable=False),
        sa.Column("monto", NUMERIC(18, 2), nullable=False),
        sa.CheckConstraint("proporcion > 0 AND proporcion <= 1", name="ck_asig_prop"),
        sa.CheckConstraint("monto >= 0", name="ck_asig_monto"),
    )
    for t in ("beneficiario_sustitucion", "asignacion_sustitucion"):
        op.execute(f"ALTER TABLE {t} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {t} FORCE ROW LEVEL SECURITY")
        op.execute(f"CREATE POLICY {t}_iso ON {t} USING ({TF}) WITH CHECK ({TF})")
        op.execute(f"GRANT SELECT, INSERT, UPDATE ON {t} TO nomina_app")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS asignacion_sustitucion CASCADE")
    op.execute("DROP TABLE IF EXISTS beneficiario_sustitucion CASCADE")
