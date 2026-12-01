"""Добавляет приветствие, значения времени по умолчанию и точные денежные типы."""

from alembic import op
import sqlalchemy as sa

revision = "a829e26a1001"
down_revision = "714e704e50ed"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("users") as table:
        table.add_column(sa.Column("welcome_message", sa.String(200)))
        table.alter_column("created_at", existing_type=sa.DateTime(), server_default=sa.func.now())
    with op.batch_alter_table("orders") as table:
        table.alter_column("created_at", existing_type=sa.DateTime(), server_default=sa.func.now())
        table.alter_column("total_price", existing_type=sa.Float(), type_=sa.Numeric(14, 2))
    with op.batch_alter_table("products") as table:
        table.alter_column("price", existing_type=sa.Float(), type_=sa.Numeric(12, 2))


def downgrade():
    with op.batch_alter_table("products") as table:
        table.alter_column("price", existing_type=sa.Numeric(12, 2), type_=sa.Float())
    with op.batch_alter_table("orders") as table:
        table.alter_column("total_price", existing_type=sa.Numeric(14, 2), type_=sa.Float())
        table.alter_column("created_at", existing_type=sa.DateTime(), server_default=None)
    with op.batch_alter_table("users") as table:
        table.alter_column("created_at", existing_type=sa.DateTime(), server_default=None)
        table.drop_column("welcome_message")
