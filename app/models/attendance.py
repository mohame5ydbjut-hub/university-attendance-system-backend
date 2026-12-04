from sqlalchemy import Column, Integer, String, DateTime, Boolean, Enum, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base
from datetime import datetime
from enum import Enum


class AttendanceStatus(str, Enum):
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    ABSENT = "absent"
    REJECTED = "rejected"
    CLOSED = "closed"


class AttendanceSession(Base):
    __tablename__ = "attendance_sessions"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("timetable_meetings.id"), nullable=False)
    instructor_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    qr_token = Column(String(255), nullable=False, unique=True)
    is_active = Column(Boolean, default=True, nullable=False)
    status = Column(Enum(AttendanceStatus), default=AttendanceStatus.OPEN, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    closed_at = Column(DateTime, nullable=True)
    audit_log = Column(String(1000), nullable=True)  # JSON string for audit trail

    meeting = relationship("TimetableMeeting", back_populates="attendance_sessions")
    instructor = relationship("User", back_populates="instructor_sessions")
    students = relationship("Enrollment", back_populates="attendance_session")
    check_ins = relationship("CheckIn", back_populates="attendance_session")


class CheckIn(Base):
    __tablename__ = "check_ins"

    id = Column(Integer, primary_key=True, index=True)
    attendance_session_id = Column(Integer, ForeignKey("attendance_sessions.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    location_lat = Column(String(50), nullable=True)
    location_lng = Column(String(50), nullable=True)
    geofence_valid = Column(Boolean, default=False, nullable=False)
    status = Column(Enum(UserStatus), default=UserStatus.PENDING_REVIEW, nullable=False)  # PENDING_REVIEW, APPROVED, ABSENT, REJECTED
    instructor_review = Column(String(1000), nullable=True)  # JSON string for review notes
    approved_at = Column(DateTime, nullable=True)
    audit_log = Column(String(1000), nullable=True)  # JSON string for audit trail

    attendance_session = relationship("AttendanceSession", back_populates="check_ins")
    student = relationship("User", back_populates="check_ins")