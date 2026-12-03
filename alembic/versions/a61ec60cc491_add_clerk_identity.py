"""Store Clerk identities while retaining legacy Ledger accounts."""

import sqlalchemy as sa
from alembic import op

revision = "a61ec60cc491"
down_revision = "b55ce9c40d41"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_index("ix_users_email", table_name="users")
    with op.batch_alter_table("users") as batch:
        batch.add_column(sa.Column("clerk_user_id", sa.String(64), nullable=True))
        batch.alter_column("hashed_password", existing_type=sa.String(225), nullable=True)
        batch.create_unique_constraint("uq_users_clerk_user_id", ["clerk_user_id"])
    active = sa.text("clerk_user_id IS NOT NULL")
    op.create_index(
        "ix_users_email", "users", ["email"], unique=True,
        postgresql_where=active, sqlite_where=active,
    )


def downgrade():
    bind = op.get_bind()
    if bind.execute(sa.text("SELECT 1 FROM users WHERE clerk_user_id IS NOT NULL LIMIT 1")).first():
        raise RuntimeError("Cannot downgrade while Clerk accounts exist. They have no Ledger passwords.")
    op.drop_index("ix_users_email", table_name="users")
    with op.batch_alter_table("users") as batch:
        batch.drop_constraint("uq_users_clerk_user_id", type_="unique")
        batch.drop_column("clerk_user_id")
        batch.alter_column("hashed_password", existing_type=sa.String(225), nullable=False)
    op.create_index("ix_users_email", "users", ["email"], unique=True)
