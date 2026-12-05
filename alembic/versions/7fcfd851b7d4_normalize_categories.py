"""Normalize existing category names."""

import sqlalchemy as sa
from alembic import op

from category_names import normalize_category

revision = "7fcfd851b7d4"
down_revision = "c2f44d904b71"
branch_labels = None
depends_on = None


def upgrade():
    connection = op.get_bind()
    for name in ("transactions", "recurring_transactions", "budgets"):
        table = sa.table(name, sa.column("id"), sa.column("category"))
        # Group by existing spelling so each spelling can be updated in one query.
        spellings = connection.scalars(sa.select(table.c.category).distinct()).all()
        for spelling in spellings:
            canonical = normalize_category(spelling) or "Uncategorized"
            if canonical != spelling:
                connection.execute(
                    table.update().where(table.c.category == spelling).values(category=canonical)
                )

    budgets = sa.table(
        "budgets", sa.column("id"), sa.column("category"),
        sa.column("user_id"), sa.column("active", sa.Boolean),
    )
    active_budgets = connection.execute(
        sa.select(budgets).where(budgets.c.active.is_(True)).order_by(budgets.c.id)
    ).all()
    seen = set()
    for budget in active_budgets:
        key = (budget.user_id, budget.category)
        if key in seen:
            connection.execute(
                budgets.update().where(budgets.c.id == budget.id).values(active=False)
            )
        seen.add(key)


def downgrade():
    raise RuntimeError("Original category spellings and merged budget statuses cannot be reconstructed.")
