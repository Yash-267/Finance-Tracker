# Ledger

Ledger is a personal finance application for recording income and expenses, reviewing monthly cash flow, setting spending limits, and tracking shared expenses. It uses a React frontend and a FastAPI backend, with Clerk handling sign-in.

## Features

| Feature | Description |
| --- | --- |
| Transactions | Record, categorize, review, and delete income and expense entries. |
| Dashboard and analytics | Review monthly income, expenses, and balances, including carryover from prior months. Explore spending by category and identify the largest expense categories. |
| Recurring transactions | Create daily, weekly, monthly, or yearly income and expense schedules. Pause or resume schedules as needed. The backend records due entries automatically and catches up on missed occurrences at startup. |
| Budgets and alerts | Set monthly spending limits by category and monitor spending against them. Alerts indicate when spending reaches 80% of a limit or reaches the full limit. |
| Shared expenses | Create groups, add members, split expenses equally or by custom amounts, and record settlements to track outstanding balances. |
| Administration | Admin specific review. Platform-wide transaction totals and recurring schedule status, and manage user roles. |

## Architecture

| Layer | Technologies |
| --- | --- |
| Frontend | React, Vite, React Router, Axios, and Recharts |
| Backend | Python, FastAPI, and Uvicorn |
| Authentication | Clerk session tokens, with application roles enforced by the backend |
| Persistence | SQLAlchemy, SQLite or PostgreSQL, and Alembic migrations |

The FastAPI application starts in `main.py`. API routes and the recurring transaction scheduler are in `router/`, database models are in `models.py`, and schema migrations are in `alembic/`. The frontend is in `frontend/`.

## Configuration

Set backend variables in the root `.env` and frontend variables in `frontend/.env`. Use keys from the same Clerk application for both services.

| Variable | Service | Purpose |
| --- | --- | --- |
| `CLERK_SECRET_KEY` | Backend | Clerk secret key used to verify session tokens. |
| `FRONTEND_URL` | Backend | Frontend origin allowed by CORS and Clerk token verification. Local development permits `http://localhost:5173` by default. |
| `DATABASE_URL` | Backend | SQLAlchemy connection URL. Defaults to `sqlite:///./expense_tracker.db`. For PostgreSQL, use the `postgresql+psycopg://` scheme. |
| `VITE_CLERK_PUBLISHABLE_KEY` | Frontend | Clerk publishable key used to initialize sign-in. |
| `VITE_API_URL` | Frontend | Backend base URL. Use `http://localhost:8000` for the local API. |

## Local development

The backend requires Python 3.13 or newer and uses uv for dependency management. The frontend uses npm and requires Node.js 20.19 or newer in the 20.x series, or Node.js 22.12 or newer.

Run the backend from the project root. Apply the database migrations before starting the API.

```sh
uv sync
uv run alembic upgrade head
uv run uvicorn main:app --reload
```

Run the frontend from `frontend/` in a separate terminal.

```sh
npm ci
npm run dev
```

Open the application at `http://localhost:5173`. FastAPI serves interactive API documentation at `http://localhost:8000/docs` and an OpenAPI schema at `http://localhost:8000/openapi.json`.

Run `npm run lint` to check the frontend and `npm run build` to generate its production assets.

## Administrator access

After the intended administrator signs in through Clerk, run the following command from the project root using the database configured for that account.

```sh
uv run python make_admin.py person@example.com
```

Administrators can open the dashboard at `/admin` and manage user roles there.
