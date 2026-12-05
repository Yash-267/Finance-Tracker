"""Canonical names shared by transactions, recurring entries, and budgets."""

CATEGORY_ALIASES = {"foof": "Food"}


def normalize_category(value: str) -> str:
    key = " ".join(value.split()).casefold()
    return CATEGORY_ALIASES.get(key, key.title())
