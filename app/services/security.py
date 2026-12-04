from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import secrets
import pyotp
from passlib.hash import argon2
from jose import JWTError, jwt
from app.core.config import settings
from app.core.security import Security as CoreSecurity


class SecurityService:
    """Core security utilities for the backend."""

    @staticmethod
    def hash_password(password: str) -> str:
        return argon2.hash(password)

    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        return argon2.verify(password, hashed)

    @staticmethod
    def create_access_token(subject: str, role: str, expires_minutes: int = 30) -> str:
        payload = {
            "sub": subject,
            "role": role,
            "exp": datetime.utcnow() + timedelta(minutes=expires_minutes),
        }
        return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)

    @staticmethod
    def decode_access_token(token: str) -> Optional[dict]:
        try:
            return jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        except JWTError:
            return None

    @staticmethod
    def generate_totp_secret() -> str:
        return pyotp.random_base32()

    @staticmethod
    def verify_totp(secret: str, token: str) -> bool:
        totp = pyotp.TOTP(secret)
        return totp.verify(token)

    @staticmethod
    def generate_recovery_code() -> str:
        return secrets.token_urlsafe(32)

    @staticmethod
    def hash_recovery_code(code: str) -> str:
        return argon2.hash(code)

    @staticmethod
    def verify_recovery_code(hashed: str, provided: str) -> bool:
        return argon2.verify(provided, hashed)

    @staticmethod
    def create_session_token(user_id: int, expires_hours: int = 24) -> str:
        payload = {
            "user_id": user_id,
            "exp": datetime.utcnow() + timedelta(hours=expires_hours),
            "type": "session",
        }
        return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)

    @staticmethod
    def decode_session_token(token: str) -> Optional[dict]:
        try:
            return jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
        except JWTError:
            return None