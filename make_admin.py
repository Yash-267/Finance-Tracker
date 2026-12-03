from argparse import ArgumentParser

from sqlalchemy import inspect, select
from sqlalchemy.exc import SQLAlchemyError

from database import SessionLocal, engine
from models import User


def main() -> None:
    parser = ArgumentParser(description="Promote a verified Clerk-backed Ledger account to admin.")
    parser.add_argument("email", nargs="?", help="Email of the Clerk-backed Ledger account")
    args = parser.parse_args()

    email = (args.email if args.email is not None else input("Ledger account email: ")).strip().lower()
    if not email or "@" not in email:
        parser.error("Enter the email address used to sign in to Ledger.")

    url = engine.url
    target = url.database if url.get_backend_name() == "sqlite" else f"{url.host}/{url.database}"
    print(f"Database: {target}", flush=True)

    try:
        with SessionLocal() as db:
            schema = inspect(db.connection())
            if not schema.has_table("users") or not any(
                column["name"] == "clerk_user_id" for column in schema.get_columns("users")
            ):
                parser.exit(1, "The target database is missing the Clerk migration. Check DATABASE_URL before running alembic upgrade head.\n")

            account = db.scalar(select(User).where(
                User.email == email,
                User.clerk_user_id.is_not(None),
            ))
            if account is None:
                parser.exit(1, "Clerk-backed account not found in this database. Sign in to Ledger first.\n")
            if account.role == "admin":
                print("This Ledger account is already an admin.")
                return
            account.role = "admin"
            db.commit()
    except SQLAlchemyError:
        parser.exit(1, "Could not update the account. Check the database connection and permissions.\n")

    print("Ledger account promoted to admin.")


if __name__ == "__main__":
    main()
