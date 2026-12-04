from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from .base import Base
from datetime import datetime


class AccountLock(Base):
    __tablename__ = "account_locks"
    __table_args__ = (
        UniqueConstraint("session_id", "token_hash", name="uq_account_lock_session_token"),
    )

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("attendance_sessions.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token_hash = Column(String(255), nullable=False, index=True)  # Hash of browser profile token
    locked_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    released_at = Column(DateTime, nullable=True)
    released_by = Column(Integer, ForeignKey("users.id"), nullable=True)  # Instructor who closed session
    release_reason = Column(String(500), nullable=True)
    audit_log = Column(String(2000), nullable=True)  # JSON string for audit trail

    session = relationship("AttendanceSession", back_populates="account_locks")
    student = relationship("User", back_populates="account_locks")
    releaser = relationship("User", back_populates="released_locks")


class BrowserProfile(Base):
    __tablename__ = "browser_profiles"

    id = Column(Integer, primary_key=True, index=True)
    token_hash = Column(String(255), nullable=False, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_activity = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)