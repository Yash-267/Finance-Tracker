import logging
import os
from functools import lru_cache

from clerk_backend_api import Clerk
from clerk_backend_api.models import ClerkErrors, SDKError
from clerk_backend_api.security.types import AuthenticateRequestOptions, TokenVerificationErrorReason
from fastapi import Depends, HTTPException, Request
from httpx import RequestError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from models import User

logger = logging.getLogger("uvicorn.error")

FRONTEND_ORIGIN = os.getenv("FRONTEND_URL", "").strip().rstrip("/")
FRONTEND_ORIGINS = [FRONTEND_ORIGIN] if FRONTEND_ORIGIN else []
if not os.getenv("RENDER"):
    FRONTEND_ORIGINS.append("http://localhost:5173")


@lru_cache(maxsize=1)
def get_clerk() -> Clerk:
    secret_key = os.getenv("CLERK_SECRET_KEY")
    if not secret_key or not FRONTEND_ORIGINS:
        logger.error("Clerk auth requires CLERK_SECRET_KEY and a frontend origin.")
        raise HTTPException(status_code=503, detail="Sign-in is unavailable.")
    return Clerk(bearer_auth=secret_key)


def get_clerk_session(request: Request, clerk: Clerk = Depends(get_clerk)) -> dict:
    if not request.headers.get("authorization", "").lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Sign in to continue.")

    state = clerk.authenticate_request(
        request,
        AuthenticateRequestOptions(authorized_parties=FRONTEND_ORIGINS, accepts_token=["session_token"]),
    )
    if state.reason in {
        TokenVerificationErrorReason.JWK_FAILED_TO_LOAD,
        TokenVerificationErrorReason.JWK_REMOTE_INVALID,
        TokenVerificationErrorReason.SERVER_ERROR,
    }:
        logger.error("Clerk session verification unavailable (%s).", state.reason.name)
        raise HTTPException(status_code=503, detail="Sign-in is temporarily unavailable.")

    claims = state.payload or {}
    if (
        not state.is_authenticated
        or claims.get("azp") not in FRONTEND_ORIGINS
        or not claims.get("sid")
        or not claims.get("sub")
        or claims.get("sts") == "pending"
    ):
        raise HTTPException(status_code=401, detail="Sign in to continue.")
    return claims


def get_current_user(
    claims: dict = Depends(get_clerk_session),
    clerk: Clerk = Depends(get_clerk),
    db: Session = Depends(get_db),
) -> User:
    clerk_user_id = claims["sub"]
    account_query = select(User).where(User.clerk_user_id == clerk_user_id)
    account = db.scalar(account_query)
    if account is not None:
        return account

    # Fetch the primary email directly from Clerk for first-time provisioning.
    try:
        identity = clerk.users.get(user_id=clerk_user_id, timeout_ms=5000)
    except (ClerkErrors, SDKError) as exc:
        if exc.status_code == 404:
            raise HTTPException(status_code=401, detail="Sign in to continue.") from None
        logger.error("Clerk user lookup failed (HTTP %s).", exc.status_code)
        raise HTTPException(status_code=502, detail="Could not load your Clerk account.") from None
    except RequestError:
        logger.error("Clerk user lookup failed because Clerk could not be reached.")
        raise HTTPException(status_code=502, detail="Could not load your Clerk account.") from None

    primary = next(
        (address for address in identity.email_addresses if address.id == identity.primary_email_address_id),
        None,
    )
    if primary is None or primary.verification is None or primary.verification.status != "verified":
        raise HTTPException(status_code=403, detail="Verify your primary email address in Clerk to continue.")

    email = primary.email_address.strip().lower()
    if not email or len(email) > 225:
        raise HTTPException(status_code=422, detail="Your Clerk email address is too long for Ledger.")
    name = " ".join(filter(None, [identity.first_name, identity.last_name]))
    account = User(
        clerk_user_id=clerk_user_id,
        email=email,
        username=(identity.username or name or email.split("@", 1)[0])[:225],
    )
    db.add(account)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        # A second request can provision the same Clerk account concurrently.
        account = db.scalar(account_query)
        if account is None:
            raise HTTPException(status_code=409, detail="This email is already in use by a Ledger account.") from None
    return account


def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user
