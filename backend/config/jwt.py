import jwt
import uuid
from datetime import datetime, timezone, timedelta
from pwdlib import PasswordHash

from ..config.config import JWT_SECRET, ACCESS_TOKEN_MINUTES, JWT_ALGORITHM, REFRESH_TOKEN_DAYS

def _now() -> datetime:
    return datetime.now(timezone.utc)

def _encode(payload: dict) -> str:
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def _decode(token: str) -> dict:
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])


def create_access_token(user_id: str, name: str, email: str) -> str:
    now = _now()
    exp = now + timedelta(minutes=ACCESS_TOKEN_MINUTES)
    payload = {
        "typ": "access",
        "sub": str(user_id),
        "name": name,
        "email": email,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    return _encode(payload)


def create_refresh_token(user_id: str, name: str,  email: str) -> str:
    now = _now()
    exp = now + timedelta(days=REFRESH_TOKEN_DAYS)
    jti = str(uuid.uuid4()) 
    payload = {
        "typ": "refresh",
        "sub": str(user_id),
        "name": name,
        "email": email,
        "jti": jti,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    token = _encode(payload)

    return (token, jti, exp)
    

# HASH PASSWORD
password_hash = PasswordHash.recommended()

def get_password_hash(password: str) -> str:
    print("password_hash type:", type(password_hash), password_hash)
    return password_hash.hash(password)


def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)
