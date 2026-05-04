"""M08 vacaciones: agregar fecha de pago en solicitudes."""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0019_m08_fecha_pago_vacaciones"
down_revision = "0018_historia_salario"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "solicitud_vacaciones",
        sa.Column("fecha_pago", sa.Date(), nullable=True),
    )
    op.execute(
        "UPDATE solicitud_vacaciones SET fecha_pago = fecha_inicio WHERE fecha_pago IS NULL"
    )
    op.alter_column("solicitud_vacaciones", "fecha_pago", nullable=False)


def downgrade() -> None:
    op.drop_column("solicitud_vacaciones", "fecha_pago")
