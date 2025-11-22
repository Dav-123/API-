from passlib.context import CryptContext
from py_paseto import create
from datetime import datetime, timedelta
import os

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
SECRET_KEY = os.getenv("SECRET_KEY", "super-secret-change-in-prod")
REFRESH_SECRET = os.getenv("REFRESH_SECRET", "refresh-secret-change-me")

# Fake DB for demo
USERS = {
    "admin": {
        "username": "admin",
        "hashed": pwd_context.hash("password123"),
        "premium": True
    }
}

def verify_password(plain, hashed):
    return pwd_context.verify(plain, hashed)

def create_tokens(username: str, premium: bool = False):
    access = create(
        key=SECRET_KEY,
        iss="auth-beast",
        sub=username,
        exp=timedelta(minutes=15),
        extra_payload={"premium": premium}
    )
    refresh = create(
        key=REFRESH_SECRET,
        iss="auth-beast",
        sub=username,
        exp=timedelta(days=30)
    )
    return access, refresh

def verify_access_token(token: str):
    from py_paseto import parse
    try:
        payload = parse(key=SECRET_KEY, token=token)
        return payload
    except:
        return None
