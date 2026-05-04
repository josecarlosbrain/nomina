"""M10 — Libranzas (Ley 1527/2012).

Revision ID: 0015
Revises: 0014
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0015_m10"
down_revision = "0014_m11"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "libranza",
        sa.Column("id", sa.dialects.postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("vinculacion_id", sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("numero_operadora", sa.String(60), nullable=False),
        sa.Column("codigo_runeol", sa.String(40), nullable=False),
        sa.Column("operadora_nombre", sa.String(200), nullable=False),
        sa.Column("tipo_cuota", sa.String(10), nullable=False),
        sa.Column("valor_cuota", sa.Numeric(18, 2), nullable=False),
        sa.Column("cuotas_totales", sa.Integer, nullable=False),
        sa.Column("cuotas_pagadas", sa.Integer, nullable=False, server_default="0"),
        sa.Column("fecha_primera_cuota", sa.Date, nullable=False),
        sa.Column("periodicidad", sa.String(20), nullable=False),
        sa.Column("cuenta_bancaria", sa.String(40), nullable=False),
        sa.Column("autorizacion_hash", sa.String(64), nullable=False),
        sa.Column("estado", sa.String(20), nullable=False),
        sa.Column("fecha_registro", sa.Date, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "tenant_id", "numero_operadora", "codigo_runeol",
            name="uq_libranza_operadora",
        ),
        sa.CheckConstraint("valor_cuota > 0", name="ck_libranza_cuota"),
        sa.CheckConstraint("cuotas_totales > 0", name="ck_libranza_total"),
        sa.CheckConstraint(
            "cuotas_pagadas >= 0 AND cuotas_pagadas <= cuotas_totales",
            name="ck_libranza_pagadas",
        ),
        sa.CheckConstraint(
            "estado IN ('REGISTRADA','ACTIVA','SUSPENDIDA','CANCELADA','CUMPLIDA','RECHAZADA')",
            name="ck_libranza_estado",
        ),
        sa.CheckConstraint("length(autorizacion_hash) = 64", name="ck_libranza_hash"),
    )
    op.create_index("ix_libranza_tenant_vinc", "libranza", ["tenant_id", "vinculacion_id"])
    op.execute("ALTER TABLE libranza ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE libranza FORCE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY rls_libranza ON libranza USING "
        "(tenant_id = current_setting('app.tenant_id')::uuid)"
    )


def downgrade() -> None:
    op.drop_table("libranza")
