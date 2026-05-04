"""M02 motor: concepto, formula_version, concepto_aplicabilidad, liquidacion_empleado.

Incluye RLS por tenant_id en todas las tablas, trigger append-only sobre formula_version,
y trigger de inmutabilidad sobre liquidacion_empleado cuando estado in (APROBADO, CERRADO).
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID

revision = "0003_m02"
down_revision = "0002_m01"
branch_labels = None
depends_on = None

TENANT_FILTER = "tenant_id::text = current_setting('app.tenant_id', true)"


def _enable_rls(table: str) -> None:
    op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
    op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY {table}_tenant_isolation ON {table} "
        f"USING ({TENANT_FILTER}) WITH CHECK ({TENANT_FILTER})"
    )


def upgrade() -> None:
    # ---------- concepto ----------
    op.create_table(
        "concepto",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("concept_code", sa.String(50), nullable=False),
        sa.Column("concept_name", sa.String(100), nullable=False),
        sa.Column("tipo", sa.String(30), nullable=False),
        sa.Column("formula", sa.String(2000), nullable=False),
        sa.Column("depends_on", ARRAY(sa.String(50)), nullable=False),
        sa.Column("priority", sa.Integer, nullable=False),
        sa.Column("rounding_rule", sa.String(20), nullable=False),
        sa.Column("is_salary_factor", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("enters_ibc", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("enters_parafiscal_base", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("is_taxable", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("legal_basis", sa.String(200), nullable=False),
        sa.Column("vigencia_desde", sa.Date, nullable=False),
        sa.Column("vigencia_hasta", sa.Date, nullable=True),
        sa.Column("applies_to_nomina_types", ARRAY(sa.String(20)), nullable=False),
        sa.Column("used_in_close", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("tenant_id", "concept_code", "vigencia_desde", name="uq_concepto_code_vig"),
        sa.CheckConstraint("priority BETWEEN 0 AND 1000", name="ck_concepto_priority"),
        sa.CheckConstraint(
            "vigencia_hasta IS NULL OR vigencia_hasta > vigencia_desde",
            name="ck_concepto_vigencia",
        ),
    )
    op.create_index("ix_concepto_tenant_code", "concepto", ["tenant_id", "concept_code"])
    _enable_rls("concepto")

    # ---------- formula_version (append-only) ----------
    op.create_table(
        "formula_version",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("concepto_id", UUID(as_uuid=True), sa.ForeignKey("concepto.id"), nullable=False),
        sa.Column("version_number", sa.Integer, nullable=False),
        sa.Column("formula_anterior", sa.String(2000), nullable=False),
        sa.Column("formula_nueva", sa.String(2000), nullable=False),
        sa.Column("usuario_id", UUID(as_uuid=True), nullable=False),
        sa.Column("acto_soporte", sa.String(200), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("concepto_id", "version_number", name="uq_fv_concepto_version"),
    )
    op.execute(
        """
        CREATE OR REPLACE FUNCTION raise_formula_version_immutable() RETURNS trigger AS $$
        BEGIN RAISE EXCEPTION 'formula_version es append-only'; END;
        $$ LANGUAGE plpgsql;
        """
    )
    op.execute(
        "CREATE TRIGGER fv_no_mutate BEFORE UPDATE OR DELETE ON formula_version "
        "FOR EACH ROW EXECUTE FUNCTION raise_formula_version_immutable()"
    )
    _enable_rls("formula_version")

    # ---------- concepto_aplicabilidad ----------
    op.create_table(
        "concepto_aplicabilidad",
        sa.Column("concepto_id", UUID(as_uuid=True), sa.ForeignKey("concepto.id"), primary_key=True),
        sa.Column("tipo_nomina_id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("aplica_desde", sa.Date, nullable=False),
        sa.Column("aplica_hasta", sa.Date, nullable=True),
    )
    _enable_rls("concepto_aplicabilidad")

    # ---------- liquidacion_empleado ----------
    op.create_table(
        "liquidacion_empleado",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("periodo_id", UUID(as_uuid=True), nullable=False),
        sa.Column("vinculacion_id", UUID(as_uuid=True), nullable=False),
        sa.Column("snapshot_version", sa.Integer, nullable=False),
        sa.Column("estado", sa.String(20), nullable=False),
        sa.Column("conceptos_calculados", JSONB, nullable=False),
        sa.Column("total_devengos", sa.Numeric(15, 6), nullable=False),
        sa.Column("total_deducciones", sa.Numeric(15, 6), nullable=False),
        sa.Column("neto", sa.Numeric(15, 6), nullable=False),
        sa.Column("input_hash", sa.String(64), nullable=False),
        sa.Column("ejecutado_por", UUID(as_uuid=True), nullable=False),
        sa.Column("ejecutado_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("periodo_id", "vinculacion_id", "snapshot_version", name="uq_liq_pvs"),
    )
    op.create_index("ix_liq_tenant_periodo", "liquidacion_empleado", ["tenant_id", "periodo_id"])
    op.create_index("ix_liq_input_hash", "liquidacion_empleado", ["input_hash"])
    op.execute(
        """
        CREATE OR REPLACE FUNCTION raise_liquidacion_inmutable() RETURNS trigger AS $$
        BEGIN
            IF (TG_OP IN ('UPDATE','DELETE')) AND OLD.estado IN ('APROBADO','CERRADO') THEN
                RAISE EXCEPTION 'liquidacion_empleado en estado % es inmutable', OLD.estado;
            END IF;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
        """
    )
    op.execute(
        "CREATE TRIGGER liq_inmutable BEFORE UPDATE OR DELETE ON liquidacion_empleado "
        "FOR EACH ROW EXECUTE FUNCTION raise_liquidacion_inmutable()"
    )
    _enable_rls("liquidacion_empleado")

    op.execute(
        "GRANT SELECT, INSERT, UPDATE ON concepto, concepto_aplicabilidad, liquidacion_empleado TO nomina_app"
    )
    op.execute("GRANT SELECT, INSERT ON formula_version TO nomina_app")


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS liq_inmutable ON liquidacion_empleado")
    op.execute("DROP FUNCTION IF EXISTS raise_liquidacion_inmutable()")
    op.execute("DROP TRIGGER IF EXISTS fv_no_mutate ON formula_version")
    op.execute("DROP FUNCTION IF EXISTS raise_formula_version_immutable()")
    for t in ("liquidacion_empleado", "concepto_aplicabilidad", "formula_version", "concepto"):
        op.execute(f"DROP TABLE IF EXISTS {t} CASCADE")
