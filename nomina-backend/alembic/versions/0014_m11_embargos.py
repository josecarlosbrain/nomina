"""M11 — Embargos judiciales.

Revision ID: 0014
Revises: 0013
Create Date: 2026-04-08
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0014_m11"
down_revision = "0013_m12"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "embargo",
        sa.Column("id", sa.dialects.postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("vinculacion_id", sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("categoria", sa.String(30), nullable=False),
        sa.Column("estado", sa.String(20), nullable=False),
        sa.Column("monto_total", sa.Numeric(18, 2), nullable=False, server_default="0"),
        sa.Column("monto_pagado", sa.Numeric(18, 2), nullable=False, server_default="0"),
        sa.Column("cuota_mensual_fija", sa.Numeric(18, 2), nullable=True),
        sa.Column("cuenta_judicial", sa.String(40), nullable=False),
        sa.Column("numero_proceso", sa.String(60), nullable=False),
        sa.Column("despacho", sa.String(200), nullable=False),
        sa.Column("fecha_auto", sa.Date, nullable=False),
        sa.Column("fecha_notificacion", sa.Date, nullable=True),
        sa.Column("oficio_digital_hash", sa.String(64), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "categoria IN ('ALIMENTOS_MENORES','ALIMENTOS_OTROS','COOPERATIVAS','ORDINARIO')",
            name="ck_embargo_categoria",
        ),
        sa.CheckConstraint(
            "estado IN ('REGISTRADO','ACTIVO','SUSPENDIDO','TERMINADO','CUMPLIDO')",
            name="ck_embargo_estado",
        ),
        sa.CheckConstraint("monto_total >= 0", name="ck_embargo_monto"),
        sa.CheckConstraint(
            "length(oficio_digital_hash) = 64", name="ck_embargo_hash_sha256"
        ),
    )
    op.create_index("ix_embargo_tenant", "embargo", ["tenant_id"])
    op.create_index(
        "ix_embargo_tenant_vinc_estado",
        "embargo",
        ["tenant_id", "vinculacion_id", "estado"],
    )
    op.execute("ALTER TABLE embargo ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE embargo FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY rls_embargo ON embargo USING "
        "(tenant_id = current_setting('app.tenant_id')::uuid)"
    )

    op.create_table(
        "comprobante_embargo",
        sa.Column("id", sa.dialects.postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "embargo_id",
            sa.dialects.postgresql.UUID(as_uuid=True),
            sa.ForeignKey("embargo.id"),
            nullable=False,
        ),
        sa.Column("periodo_id", sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("monto_aplicado", sa.Numeric(18, 2), nullable=False),
        sa.Column("cuenta_judicial", sa.String(40), nullable=False),
        sa.Column("numero_consignacion", sa.String(40), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.execute("ALTER TABLE comprobante_embargo ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE comprobante_embargo FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY rls_comp_embargo ON comprobante_embargo USING "
        "(tenant_id = current_setting('app.tenant_id')::uuid)"
    )


def downgrade() -> None:
    op.drop_table("comprobante_embargo")
    op.drop_table("embargo")
