A monthly finance tracker that tracks user's expenses, income and transactions.
added Recursive transactions feature for autopays.
added an admin role to track the users, overall money flow
added spliting expenses feature

## Account signup

Run `uv run alembic upgrade head` before deploying the backend. Deploy the backend
and frontend together so the registration page can use the email verification flow.
Signup and password reset share the Brevo settings `FRONTEND_URL` (the HTTPS origin
of the frontend), `BREVO_API_KEY`, and `PASSWORD_RESET_FROM` (a verified Brevo sender).
For local development, set `FRONTEND_URL` to the localhost frontend and
`PASSWORD_RESET_CONSOLE=1` to print signup and reset links in the backend log.
