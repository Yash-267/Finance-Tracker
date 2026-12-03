A monthly finance tracker that tracks user's expenses, income and transactions.
added Recursive transactions feature for autopays.
added an admin role to track the users, overall money flow
added spliting expenses feature

## Authentication with Clerk

Enable email and password sign-in with required email verification in Clerk.
Clerk handles signup, verification, passwords, and recovery. To retain the
special-character rule, enable it under Clerk's password requirements if your
plan supports custom password complexity.

For local testing, use your Clerk development instance and configure these files:

- `frontend/.env` has `VITE_CLERK_PUBLISHABLE_KEY` and
  `VITE_API_URL=http://localhost:8000`.
- The root `.env` has `CLERK_SECRET_KEY` and
  `FRONTEND_URL=http://localhost:5173`.
- In the backend terminal, set `$env:DATABASE_URL = "sqlite:///./ledger-auth-local.db"`
  to use a separate SQLite database. Run `uv run alembic upgrade head` and
  `uv run uvicorn main:app --reload --port 8000`.
- In the frontend directory, run `npm ci` and `npm run dev -- --port 5173 --strictPort`.

Sign up and open Ledger once to create your local profile. From the backend
terminal, run `uv run python make_admin.py your.email@example.com` to promote
that profile. The command updates the database selected by `DATABASE_URL`.

For production, create a Clerk production instance with a custom domain and add
the DNS records Clerk provides. Set the live publishable key in Vercel and the
live secret key in Render. Set Render's `FRONTEND_URL` to the custom HTTPS frontend
origin and Vercel's `VITE_API_URL` to the Render API URL.

1. Apply the Clerk identity migration with `uv run alembic upgrade a61ec60cc491`
   against Supabase. Use this target for any automatic migration step during the
   cutover.
2. Deploy the Clerk backend and frontend, then verify sign-in on the live site.
3. Run `uv run alembic upgrade head` against Supabase once the old backend is
   retired. This permanently removes legacy password hashes and token tables.

Existing Ledger users and finance records remain in the database. A fresh Clerk
signup receives a new Ledger user ID even if a legacy account used the same
email.
