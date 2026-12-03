"""Add email verification tokens for account creation."""

import sqlalchemy as sa
from alembic import op

revision = "b55ce9c40d41"
down_revision = "06ee814ba6d1"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "signup_tokens",
        sa.Column("email", sa.String(225), primary_key=True),
        sa.Column("token_hash", sa.String(64), nullable=False, unique=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
    )
    if op.get_context().dialect.name == "postgresql":
        op.execute("ALTER TABLE signup_tokens ENABLE ROW LEVEL SECURITY")


def downgrade():
    op.drop_table("signup_tokens")
