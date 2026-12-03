"""Remove the authentication storage replaced by Clerk."""

from alembic import op

revision = "c2f44d904b71"
down_revision = "a61ec60cc491"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_table("password_reset_tokens")
    op.drop_table("signup_tokens")
    with op.batch_alter_table("users") as batch:
        batch.drop_column("hashed_password")


def downgrade():
    raise RuntimeError("Deleted password hashes and verification tokens cannot be restored by Alembic.")
