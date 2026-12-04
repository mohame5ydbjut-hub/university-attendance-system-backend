from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.session import get_db
from app.models.user import User
from app.core.security import Security
from app.schemas.user import LoginRequest, PasswordChangeRequest, ActivationRequest, ActivationResponse, PasswordResetRequest, PasswordResetConfirm, ActivationTokenRequest
from app.services.security import (
    get_password_hash,
    verify_password as verify_pw,
    create_access_token as create_jwt_token,
    decode_access_token,
    TOTPService
)
from app.services.auth import (
    authenticate_user,
    create_activation_token,
    verify_activation_token,
    get_user_by_email,
    create_recovery_codes,
    verify_recovery_code_token,
    hash_recovery_code
)
import pyotp


class AuthService:
    @staticmethod
    def authenticate_user(email: str, password: str, db: Session):
        user = db.query(User).filter(User.email == email, User.status != UserStatus.DELETED).first()
        if user and Security.verify_password(password, user.password_hash):
            return user
        return None

    @staticmethod
    def get_user_by_email(email: str, db: Session):
        user = db.query(User).filter(User.email == email, User.status != UserStatus.DELETED).first()
        return user

    @staticmethod
    def create_activation_token(email: str, db: Session):
        user = db.query(User).filter(User.email == email, User.status != UserStatus.DELETED).first()
        if not user:
            return None

        import secrets
        token = secrets.token_urlsafe(32)
        user.activation_token = token
        user.activation_token_expires = datetime.utcnow() + timedelta(minutes=30)
        db.commit()
        return user

    @staticmethod
    def verify_activation_token(token: str, db: Session):
        user = db.query(User).filter(User.activation_token == token, User.activation_token_expires > datetime.utcnow()).first()
        if user:
            return user
        return None

    @staticmethod
    def create_recovery_codes(user: User, db: Session):
        import secrets
        import json
        codes = []
        for _ in range(5):  # Generate 5 recovery codes
            codes.append(secrets.token_urlsafe(32))
        user.recovery_codes = json.dumps(codes)
        user.recovery_codes_expires = datetime.utcnow() + timedelta(days=1)
        db.commit()

    @staticmethod
    def verify_recovery_code_token(token: str, new_password: str, db: Session):
        user = db.query(User).filter(User.recovery_codes != None).first()
        if not user:
            return False

        import json
        try:
            codes = json.loads(user.recovery_codes)
            if token in codes:
                # In real implementation, verify password and mark code as used
                user.recovery_codes = None  # Invalidate code
                db.commit()
                return True
        except:
            return False
        return False