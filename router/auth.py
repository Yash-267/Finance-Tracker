from datetime import datetime, timedelta, timezone
from hashlib import sha256
from secrets import token_urlsafe

from email_validator import EmailNotValidError, validate_email
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from schemas import AccountDelete, ForgotPassword, ResetPassword, SignupRequest, UserCreate, UserLogin
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import delete, func, or_, select, update
from models import (
    Budget, BudgetAlert, ExpenseShare, Group, GroupExpense, GroupMember,
    PasswordResetToken, RecurringTransaction, Settlement, SignupToken, Transaction, User,
)
from database import SessionLocal, get_db
from mailer import send_password_reset, send_signup_verification
from security import hash_password, verify_password, create_access_token, get_current_user, validate_new_password

router = APIRouter(prefix="/auth", tags=["auth"])


def normalize_signup_email(email: str) -> str:
    try:
        address = validate_email(email.strip(), check_deliverability=False, allow_smtputf8=False)
    except EmailNotValidError:
        raise HTTPException(status_code=400, detail="Enter a valid email address.") from None
    if len(address.ascii_email) > 225:
        raise HTTPException(status_code=400, detail="Enter an email address up to 225 characters.")
    return address.ascii_email


def find_user(db: Session, email: str) -> User | None:
    email = email.strip()
    user = db.scalar(select(User).where(User.email == email))
    if user is not None:
        return user
    try:
        normalized = normalize_signup_email(email)
    except HTTPException:
        return None
    return db.scalar(select(User).where(User.email == normalized))


def issue_signup_verification(email: str) -> None:
    with SessionLocal() as db:
        if find_user(db, email) is not None:
            return

        token = token_urlsafe(32)
        token_hash = sha256(token.encode()).hexdigest()
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=30)
        replaced = db.execute(
            update(SignupToken)
            .where(SignupToken.email == email, SignupToken.expires_at <= expires_at - timedelta(minutes=5))
            .values(token_hash=token_hash, expires_at=expires_at)
            .returning(SignupToken.email)
        ).scalar_one_or_none()
        if replaced is None:
            if db.get(SignupToken, email) is not None:
                return
            db.add(SignupToken(email=email, token_hash=token_hash, expires_at=expires_at))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            return

    send_signup_verification(email, token)


def issue_password_reset(email: str) -> None:
    with SessionLocal() as db:
        user = find_user(db, email)
        if user is None:
            return
        user_id = user.id
        email = user.email

        token = token_urlsafe(32)
        token_hash = sha256(token.encode()).hexdigest()
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=30)
        # At most one reset email per account every five minutes.
        replaced = db.execute(
            update(PasswordResetToken)
            .where(
                PasswordResetToken.user_id == user_id,
                PasswordResetToken.expires_at <= expires_at - timedelta(minutes=5),
            )
            .values(token_hash=token_hash, expires_at=expires_at)
            .returning(PasswordResetToken.user_id)
        ).scalar_one_or_none()
        if replaced is None:
            if db.get(PasswordResetToken, user_id) is not None:
                return
            db.add(PasswordResetToken(user_id=user_id, token_hash=token_hash, expires_at=expires_at))
        try:
            db.commit()
        except IntegrityError:
            # A concurrent request already inserted a token, or the user was deleted.
            db.rollback()
            return

    send_password_reset(email, token)


@router.post("/forgot-password", status_code=202)
def forgot_password(request: ForgotPassword, background_tasks: BackgroundTasks):
    background_tasks.add_task(issue_password_reset, request.email.strip())
    return {"message": "If an account matches that email, a reset link will be sent."}


@router.post("/reset-password", status_code=204)
def reset_password(request: ResetPassword, db: Session = Depends(get_db)):
    validate_new_password(request.password)
    user_id = db.execute(
        delete(PasswordResetToken)
        .where(
            PasswordResetToken.token_hash == sha256(request.token.encode()).hexdigest(),
            PasswordResetToken.expires_at > datetime.now(timezone.utc),
        )
        .returning(PasswordResetToken.user_id)
    ).scalar_one_or_none()
    if user_id is None:
        raise HTTPException(status_code=400, detail="This reset link is invalid or has expired.")

    db.execute(update(User).where(User.id == user_id).values(hashed_password=hash_password(request.password)))
    db.commit()

@router.post("/register", status_code=202)
def register_user(request: SignupRequest, background_tasks: BackgroundTasks):
    email = normalize_signup_email(request.email)
    background_tasks.add_task(issue_signup_verification, email)
    return {"message": "If this address is available, a verification link will be sent."}


@router.post("/verify-email", status_code=204)
def verify_signup(request: UserCreate, db: Session = Depends(get_db)):
    validate_new_password(request.password)
    username = request.username.strip()
    if not username:
        raise HTTPException(status_code=400, detail="Enter a username.")

    email = db.execute(
        delete(SignupToken)
        .where(
            SignupToken.token_hash == sha256(request.token.encode()).hexdigest(),
            SignupToken.expires_at > datetime.now(timezone.utc),
        )
        .returning(SignupToken.email)
    ).scalar_one_or_none()
    if email is None:
        raise HTTPException(status_code=400, detail="This verification link is invalid or has expired.")

    db.add(User(username=username, email=email, hashed_password=hash_password(request.password)))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="This verification link can no longer be used.") from None

#Login
@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = find_user(db, user.email)
    if not db_user:
        raise HTTPException(status_code=400, detail="Invalid email or password")

    if not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=400, detail="Invalid email or password")

    token = create_access_token(db_user)
    return {
        "message": "Login successful",
        "access_token": token, 
        "token_type": "bearer", 
        "user_id": db_user.id
    }   

#Current user profile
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
    confirmation: AccountDelete,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(confirmation.password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect password")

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
    db.commit()
