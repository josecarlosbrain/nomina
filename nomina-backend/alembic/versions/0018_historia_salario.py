"""Historia de salarios — snapshot inmutable de cambios.

historia_cargo ya existe desde 0002 (BR-M01-04).

Revision ID: 0018_historia_salario
Revises: 0017_empleado_full
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import NUMERIC, UUID

revision = "0018_historia_salario"
down_revision = "0017_empleado_full"
branch_labels = None
depends_on = None

TF = "tenant_id::text = current_setting('app.tenant_id', true)"


def upgrade() -> None:
    op.create_table(
        "historia_salario",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column(
            "vinculacion_id",
            UUID(as_uuid=True),
            sa.ForeignKey("vinculacion.id"),
            nullable=False,
        ),
        sa.Column("salario", NUMERIC(15, 2), nullable=False),
        sa.Column("desde", sa.Date, nullable=False),
        sa.Column("hasta", sa.Date, nullable=True),
        sa.Column("motivo", sa.String(40), nullable=False),
        sa.Column("acto_soporte", sa.String(255), nullable=True),
        sa.Column("usuario_id", UUID(as_uuid=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint("salario > 0", name="ck_hsal_positivo"),
        sa.CheckConstraint(
            "motivo IN ('INICIAL','AUMENTO_LEGAL','AUMENTO_VOLUNTARIO',"
            "'AJUSTE_RETROACTIVO','PROMOCION','REUBICACION','CONVENCIONAL')",
            name="ck_hsal_motivo",
        ),
        sa.CheckConstraint("hasta IS NULL OR hasta >= desde", name="ck_hsal_rango"),
    )
    op.create_index(
        "ix_hsal_vinc_desde",
        "historia_salario",
        ["tenant_id", "vinculacion_id", "desde"],
    )

    op.execute("ALTER TABLE historia_salario ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE historia_salario FORCE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY hsal_iso ON historia_salario USING ({TF}) WITH CHECK ({TF})"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON historia_salario TO nomina_app")

    # Trigger: append-only sobre histórico cerrado
    op.execute("""
        CREATE OR REPLACE FUNCTION tg_hsal_inmutable()
        RETURNS TRIGGER AS $$
        BEGIN
            IF OLD.hasta IS NOT NULL THEN
                RAISE EXCEPTION 'historia_salario cerrada es inmutable (id=%)', OLD.id;
            END IF;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)
    op.execute(
        "CREATE TRIGGER hsal_no_modificar_cerradas BEFORE UPDATE OR DELETE "
        "ON historia_salario FOR EACH ROW WHEN (OLD.hasta IS NOT NULL) "
        "EXECUTE FUNCTION tg_hsal_inmutable()"
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS hsal_no_modificar_cerradas ON historia_salario")
    op.execute("DROP FUNCTION IF EXISTS tg_hsal_inmutable()")
    op.execute("DROP TABLE IF EXISTS historia_salario CASCADE")
