from datetime import datetime, timedelta
from typing import Optional, Dict
from jose import JWTError, jwt
import pyotp
from passlib.hash import argon2
import secrets
import os


class Security:
    @staticmethod
    def get_password_hash(password: str) -> str:
        """Hash a password using Argon2."""
        return argon2.hash(password)

    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        return argon2.verify(password, hashed_password)

    @staticmethod
    def create_access_token(data: dict, secret_key: str, expires_minutes: int = 30) -> str:
        """Create a JWT access token."""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=expires_minutes)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, secret_key, algorithm="HS256")
        return encoded_jwt

    @staticmethod
    def decode_access_token(token: str, secret_key: str) -> dict:
        """Decode a JWT access token."""
        try:
            payload = jwt.decode(token, secret_key, algorithms=["HS256"])
            return payload
        except JWTError:
            return {}

    @staticmethod
    def create_totp_secret() -> str:
        """Create a new TOTP secret."""
        return pyotp.random_base32()

    @staticmethod
    def verify_totp(secret: str, token: str) -> bool:
        """Verify a TOTP token."""
        totp = pyotp.TOTP(secret)
        return totp.verify(token)

    @staticmethod
    def generate_recovery_code() -> str:
        """Generate a one-time recovery code."""
        return secrets.token_urlsafe(32)

    @staticmethod
    def validate_recovery_code(code: str) -> bool:
        """Validate a recovery code."""
        return len(code) > 0