"""Add Paystack Connect account linkage to merchants."""
from alembic import op
import sqlalchemy as sa
revision = "0002_paystack_connect"
down_revision = "0001_core_processing"
branch_labels = None
depends_on = None
def upgrade():
    op.add_column("merchants", sa.Column("paystack_connect_account_id", sa.String(80), nullable=True))
    op.add_column("merchants", sa.Column("paystack_connect_setup_link", sa.Text(), nullable=True))
    op.add_column("merchants", sa.Column("paystack_connect_status", sa.String(30), nullable=False, server_default="not_created"))
    op.create_unique_constraint("uq_merchants_connect_account", "merchants", ["paystack_connect_account_id"])
def downgrade():
    op.drop_constraint("uq_merchants_connect_account", "merchants", type_="unique")
    op.drop_column("merchants", "paystack_connect_status")
    op.drop_column("merchants", "paystack_connect_setup_link")
    op.drop_column("merchants", "paystack_connect_account_id")
