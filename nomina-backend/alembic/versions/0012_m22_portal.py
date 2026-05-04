"""M22 portal: sesión y audit log de accesos (POST_RETIREMENT_ACCESS)."""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB, UUID

revision = "0012_m22"
down_revision = "0011_m09"
branch_labels = None
depends_on = None

TF = "tenant_id::text = current_setting('app.tenant_id', true)"


def upgrade() -> None:
    op.create_table(
        "portal_sesion",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("vinculacion_id", UUID(as_uuid=True), nullable=False),
        sa.Column("estado", sa.String(15), nullable=False),
        sa.Column("fecha_retiro", sa.Date, nullable=True),
        sa.Column("ultimo_acceso", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "estado IN ('ACTIVA','SUSPENDIDA','TERMINADA')", name="ck_portal_estado"
        ),
    )

    op.create_table(
        "portal_audit_log",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("vinculacion_id", UUID(as_uuid=True), nullable=False),
        sa.Column("motivo", sa.String(50), nullable=False),
        sa.Column("recurso", sa.String(50), nullable=False),
        sa.Column("detalle", JSONB, nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index(
        "ix_portal_audit_motivo_fecha",
        "portal_audit_log",
        ["motivo", "created_at"],
    )

    for t in ("portal_sesion", "portal_audit_log"):
        op.execute(f"ALTER TABLE {t} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {t} FORCE ROW LEVEL SECURITY")
        op.execute(f"CREATE POLICY {t}_iso ON {t} USING ({TF}) WITH CHECK ({TF})")
        op.execute(f"GRANT SELECT, INSERT, UPDATE ON {t} TO nomina_app")

    # Trigger: portal_audit_log es append-only
    op.execute("""
        CREATE OR REPLACE FUNCTION tg_portal_audit_append_only()
        RETURNS TRIGGER AS $$
        BEGIN
            RAISE EXCEPTION 'portal_audit_log es append-only (LEGAL-07)';
        END;
        $$ LANGUAGE plpgsql;
    """)
    op.execute(
        "CREATE TRIGGER portal_audit_no_update BEFORE UPDATE OR DELETE "
        "ON portal_audit_log FOR EACH ROW EXECUTE FUNCTION tg_portal_audit_append_only()"
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS portal_audit_no_update ON portal_audit_log")
    op.execute("DROP FUNCTION IF EXISTS tg_portal_audit_append_only()")
    op.execute("DROP TABLE IF EXISTS portal_audit_log CASCADE")
    op.execute("DROP TABLE IF EXISTS portal_sesion CASCADE")
