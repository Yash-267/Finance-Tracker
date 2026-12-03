import logging

from clerk_backend_api import Clerk
from clerk_backend_api.models import ClerkErrors, SDKError
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from httpx import RequestError
from sqlalchemy import delete, or_, select, update
from sqlalchemy.orm import Session

from database import get_db
from models import (
    Budget, BudgetAlert, ExpenseShare, Group, GroupExpense, GroupMember,
    RecurringTransaction, Settlement, Transaction, User,
)
from security import get_clerk, get_clerk_session, get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger("uvicorn.error")


@router.get("/me")
def profile(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "role": current_user.role
    }


@router.delete("/me", status_code=204)
def delete_account(
    claims: dict = Depends(get_clerk_session),
    clerk: Clerk = Depends(get_clerk),
    db: Session = Depends(get_db),
):
    factors = claims.get("fva")
    if not factors or not 0 <= factors[0] < 10:
        return JSONResponse(
            status_code=403,
            content={"clerk_error": {
                "type": "forbidden",
                "reason": "reverification-error",
                "metadata": {"reverification": {"level": "first_factor", "afterMinutes": 10}},
            }},
        )

    current_user = db.scalar(select(User).where(User.clerk_user_id == claims["sub"]).with_for_update())
    if current_user is None:
        raise HTTPException(status_code=404, detail="Ledger account not found.")
    user_id = current_user.id
    # Preserve shared groups by assigning ownership to the earliest remaining member.
    successor = (
        select(GroupMember.user_id)
        .where(GroupMember.group_id == Group.id, GroupMember.user_id != user_id)
        .order_by(GroupMember.joined_at, GroupMember.id)
        .limit(1)
        .scalar_subquery()
    )
    db.execute(
        update(Group).where(Group.created_by == user_id, successor.is_not(None))
        .values(created_by=successor)
    )
    owned_groups = select(Group.id).where(Group.created_by == user_id)
    removed_expenses = or_(GroupExpense.paid_by == user_id, GroupExpense.group_id.in_(owned_groups))
    expense_ids = select(GroupExpense.id).where(removed_expenses)
    budget_ids = select(Budget.id).where(Budget.user_id == user_id)

    db.execute(delete(ExpenseShare).where(or_(
        ExpenseShare.user_id == user_id, ExpenseShare.group_expense_id.in_(expense_ids),
    )))
    db.execute(delete(GroupExpense).where(removed_expenses))
    db.execute(delete(Settlement).where(or_(
        Settlement.paid_by == user_id, Settlement.paid_to == user_id,
        Settlement.group_id.in_(owned_groups),
    )))
    db.execute(delete(GroupMember).where(or_(
        GroupMember.user_id == user_id, GroupMember.group_id.in_(owned_groups),
    )))
    db.execute(delete(Group).where(Group.created_by == user_id))
    db.execute(delete(BudgetAlert).where(or_(
        BudgetAlert.user_id == user_id, BudgetAlert.budget_id.in_(budget_ids),
    )))
    for model in (Budget, Transaction, RecurringTransaction):
        db.execute(delete(model).where(model.user_id == user_id))
    db.delete(current_user)
    db.flush()
    try:
        clerk.users.delete(user_id=claims["sub"], timeout_ms=5000)
    except (ClerkErrors, SDKError) as exc:
        if exc.status_code != 404:
            db.rollback()
            logger.error("Clerk account deletion failed (HTTP %s).", exc.status_code)
            raise HTTPException(status_code=502, detail="Could not delete your Clerk account. Try again.") from None
    except RequestError:
        db.rollback()
        logger.error("Clerk account deletion failed because Clerk could not be reached.")
        raise HTTPException(status_code=502, detail="Could not delete your Clerk account. Try again.") from None
    db.commit()
