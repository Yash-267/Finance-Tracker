import json
import logging
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

logger = logging.getLogger("uvicorn.error")


def send_password_reset(email: str, token: str) -> None:
    send_auth_link(email, token, "reset-password", "Reset your Ledger password",
                   "Use this link within 30 minutes to set a new password")


def send_signup_verification(email: str, token: str) -> None:
    send_auth_link(email, token, "verify-email", "Verify your email for Ledger",
                   "Use this link within 30 minutes to verify your email and create your Ledger account")


def send_auth_link(email: str, token: str, path: str, subject: str, instructions: str) -> None:
    frontend_url = os.getenv("FRONTEND_URL", "").rstrip("/")
    origin = urlsplit(frontend_url)
    console = os.getenv("PASSWORD_RESET_CONSOLE") == "1"
    link = f"{frontend_url}/{path}#{urlencode({'token': token})}"

    if console and origin.hostname in {"localhost", "127.0.0.1"} and not os.getenv("RENDER"):
        logger.info("Local %s link: %s", path, link)
        return

    api_key = os.getenv("BREVO_API_KEY")
    sender = os.getenv("PASSWORD_RESET_FROM")
    if origin.scheme != "https" or not origin.hostname or not api_key or not sender:
        logger.error("Ledger email requires FRONTEND_URL, BREVO_API_KEY, and PASSWORD_RESET_FROM.")
        return

    payload = {
        "sender": {"email": sender, "name": "Ledger"},
        "to": [{"email": email}],
        "subject": subject,
        "textContent": f"{instructions}:\n{link}\n\n"
        "If you didn't request this, you can ignore this email.",
    }
    request = Request(
        "https://api.brevo.com/v3/smtp/email",
        data=json.dumps(payload).encode(),
        headers={"api-key": api_key, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=10):
            pass
    except HTTPError as exc:
        logger.error("Ledger email provider returned HTTP %s.", exc.code)
    except (URLError, TimeoutError):
        logger.error("Ledger email provider could not be reached.")
