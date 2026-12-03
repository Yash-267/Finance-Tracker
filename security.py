from pwdlib import PasswordHash
from hashlib import sha256
import re
import jwt
from datetime import datetime, timedelta, timezone
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends, HTTPException
from database import get_db
from sqlalchemy.orm import Session
from sqlalchemy import select
from models import User
from dotenv import load_dotenv
import os

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

security = HTTPBearer()

pwd_context = PasswordHash.recommended()

COMMON_PASSWORDS = {
    "12345678", "123456789", "1234567890", "qwerty123", "qwertyuiop",
    "123456789012345", "1234567890123456", "abcdefghijklmnop",
    "qwertyuiopasdfgh", "qwertyuiopasdfghjkl", "iloveyouiloveyou",
    "correcthorsebatterystaple",
}


def validate_new_password(password: str) -> None:
    if not 8 <= len(password) <= 128:
        raise HTTPException(status_code=400, detail="Use 8 to 128 characters for your password.")
    if not re.search(r"[\x21-\x2f\x3a-\x40\x5b-\x60\x7b-\x7e]", password):
        raise HTTPException(status_code=400, detail="Include at least one special character, such as !, @, or #.")
    simplified = "".join(char for char in password.casefold() if char.isalnum())
    if (
        not password.strip()
        or simplified in COMMON_PASSWORDS
        or re.fullmatch(r"(password|letmein|ledger|admin)[0-9]*", simplified)
        or re.fullmatch(r"(.{1,4})\1+", password.casefold(), flags=re.DOTALL)
    ):
        raise HTTPException(status_code=400, detail="That password is easy to guess. Choose a different passphrase or generate a password.")


def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed: str):
    return pwd_context.verify(plain_password, hashed)

def create_access_token(user: User):
    expiry = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": str(user.id),
        "account": sha256(user.hashed_password.encode()).hexdigest(),
        "exp": expiry
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token

def verify_token(token:str, db:Session):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload.get("sub"))

        if not user_id:
            return None
        
        user = db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
        if not user or payload.get("account") != sha256(user.hashed_password.encode()).hexdigest():
            return None

        return user
    
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db:Session = Depends(get_db)):
    token = credentials.credentials
    user = verify_token(token, db)

    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")

    return user

def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

