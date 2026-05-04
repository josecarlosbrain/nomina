"""M12 liquidación definitiva y nómina electrónica DIAN."""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import NUMERIC, UUID

revision = "0013_m12"
down_revision = "0012_m22"
branch_labels = None
depends_on = None

TF = "tenant_id::text = current_setting('app.tenant_id', true)"


def upgrade() -> None:
    op.create_table(
        "liquidacion_definitiva",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("vinculacion_id", UUID(as_uuid=True), nullable=False),
        sa.Column("fecha_ingreso", sa.Date, nullable=False),
        sa.Column("fecha_retiro", sa.Date, nullable=False),
        sa.Column("causal", sa.String(20), nullable=False),
        sa.Column("dias_trabajados", sa.Integer, nullable=False),
        sa.Column("salario_base_liquidacion", NUMERIC(18, 2), nullable=False),
        sa.Column("cesantias", NUMERIC(18, 2), nullable=False),
        sa.Column("intereses_cesantias", NUMERIC(18, 2), nullable=False),
        sa.Column("prima_servicios", NUMERIC(18, 2), nullable=False),
        sa.Column("vacaciones", NUMERIC(18, 2), nullable=False),
        sa.Column("indemnizacion_moratoria", NUMERIC(18, 2), nullable=False, server_default="0"),
        sa.Column("total", NUMERIC(18, 2), nullable=False),
        sa.Column("estado", sa.String(15), nullable=False, server_default="BORRADOR"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("fecha_retiro >= fecha_ingreso", name="ck_def_fechas"),
        sa.CheckConstraint(
            "causal IN ('RENUNCIA','DESPIDO_JUSTO','DESPIDO_INJUSTO','MUTUO_ACUERDO','PENSION','FIN_CONTRATO')",
            name="ck_def_causal",
        ),
        sa.CheckConstraint(
            "estado IN ('BORRADOR','APROBADA','PAGADA','ANULADA')", name="ck_def_estado"
        ),
    )

    op.create_table(
        "dian_nomina_electronica",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column(
            "liquidacion_id", UUID(as_uuid=True),
            sa.ForeignKey("liquidacion_definitiva.id"), nullable=False,
        ),
        sa.Column("numero", sa.String(40), nullable=False),
        sa.Column("cune", sa.String(128), nullable=False),
        sa.Column("fecha_generacion", sa.DateTime(timezone=True), nullable=False),
        sa.Column("xml", sa.Text, nullable=False),
        sa.Column("estado_dian", sa.String(20), nullable=False, server_default="PENDIENTE"),
        sa.UniqueConstraint("tenant_id", "numero", name="uq_dian_consecutivo"),
        sa.UniqueConstraint("cune", name="uq_dian_cune"),
    )

    # Trigger: nómina electrónica inmutable una vez APROBADA/ACEPTADA
    op.execute("""
        CREATE OR REPLACE FUNCTION tg_dian_inmutable()
        RETURNS TRIGGER AS $$
        BEGIN
            IF OLD.estado_dian IN ('ACEPTADA','PAGADA') THEN
                RAISE EXCEPTION 'nomina electronica inmutable tras ACEPTADA (LEGAL-06)';
            END IF;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)
    op.execute(
        "CREATE TRIGGER dian_inmutable BEFORE UPDATE OR DELETE "
        "ON dian_nomina_electronica FOR EACH ROW EXECUTE FUNCTION tg_dian_inmutable()"
    )

    for t in ("liquidacion_definitiva", "dian_nomina_electronica"):
        op.execute(f"ALTER TABLE {t} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {t} FORCE ROW LEVEL SECURITY")
        op.execute(f"CREATE POLICY {t}_iso ON {t} USING ({TF}) WITH CHECK ({TF})")
        op.execute(f"GRANT SELECT, INSERT, UPDATE ON {t} TO nomina_app")


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS dian_inmutable ON dian_nomina_electronica")
    op.execute("DROP FUNCTION IF EXISTS tg_dian_inmutable()")
    op.execute("DROP TABLE IF EXISTS dian_nomina_electronica CASCADE")
    op.execute("DROP TABLE IF EXISTS liquidacion_definitiva CASCADE")
