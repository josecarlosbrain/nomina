"""Catálogo unificado de entidades de seguridad social.

Tabla única con discriminador ``tipo`` para EPS, AFP, FONDO_CESANTIAS, ARL y CCF.
Tarifa opcional para ARL (clase de riesgo) y para CCF (porcentaje del 4% del aporte
empleador). Multi-tenant con RLS forzado.

Revision ID: 0016_entidades
Revises: 0015_m10
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import NUMERIC, UUID

revision = "0016_entidades"
down_revision = "0015_m10"
branch_labels = None
depends_on = None

TF = "tenant_id::text = current_setting('app.tenant_id', true)"


def upgrade() -> None:
    op.create_table(
        "entidad_seguridad_social",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("tipo", sa.String(20), nullable=False),
        sa.Column("codigo", sa.String(20), nullable=False),
        sa.Column("nombre", sa.String(200), nullable=False),
        sa.Column("nit", sa.String(20), nullable=True),
        sa.Column("regimen", sa.String(20), nullable=True),  # solo para AFP: RAIS / RPM
        sa.Column("clase_riesgo", sa.String(5), nullable=True),  # solo para ARL: I..V
        sa.Column("tarifa", NUMERIC(8, 6), nullable=True),  # opcional, depende del tipo
        sa.Column("activa", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "tipo IN ('EPS','AFP','FONDO_CESANTIAS','ARL','CCF','OPERADOR_PILA')",
            name="ck_ent_tipo",
        ),
        sa.UniqueConstraint("tenant_id", "tipo", "codigo", name="uq_ent_tenant_tipo_codigo"),
    )
    op.create_index(
        "ix_ent_tenant_tipo_activa",
        "entidad_seguridad_social",
        ["tenant_id", "tipo", "activa"],
    )

    op.execute("ALTER TABLE entidad_seguridad_social ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE entidad_seguridad_social FORCE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY ent_iso ON entidad_seguridad_social USING ({TF}) WITH CHECK ({TF})"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE ON entidad_seguridad_social TO nomina_app")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS entidad_seguridad_social CASCADE")
