from collections import defaultdict, deque
from time import monotonic
from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel, Field
from app.core.config import settings
from app.core.security import Security
from app.demo_store import authenticate

router = APIRouter(tags=["auth"])
_attempts: dict[str, deque[float]] = defaultdict(deque)


class DemoLoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=200)


def _rate_limited(client_key: str) -> bool:
    now = monotonic()
    attempts = _attempts[client_key]
    while attempts and now - attempts[0] > settings.login_rate_window_seconds:
        attempts.popleft()
    if len(attempts) >= settings.login_rate_limit:
        return True
    attempts.append(now)
    return False


@router.post("/login")
def login(payload: DemoLoginRequest, request: Request):
    client_key = request.client.host if request.client else "unknown"
    if _rate_limited(client_key):
        raise HTTPException(status_code=429, detail="تم تجاوز عدد المحاولات. حاول لاحقاً.")
    user = authenticate(str(payload.email), payload.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="بيانات الدخول غير صحيحة")
    token = Security.create_access_token({"sub": user["email"], "role": user["role"]}, settings.jwt_secret_key)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {"email": user["email"], "name": user["name"], "role": user["role"]},
        "demo": True,
    }
