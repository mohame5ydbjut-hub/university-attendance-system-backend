from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base
import enum


class UserStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    DELETED = "deleted"
    PENDING_ACTIVATION = "pending_activation"
    PENDING_PASSWORD_CHANGE = "pending_password_change"
    OPEN = "open"  # For attendance sessions
    PENDING_REVIEW = "pending_review"  # For attendance check-ins


class Role(str, enum.Enum):
    STUDENT = "student"
    FACULTY = "faculty"
    COLLEGE_PRESIDENT = "college_president"
    UNIVERSITY_PRESIDENT = "university_president"


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("email", name="uq_user_email"),
        UniqueConstraint("student_id", name="uq_user_student_id"),
    )

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), nullable=False, unique=True, index=True)
    student_id = Column(String(50), nullable=True, unique=True, index=True)
    name = Column(String(100), nullable=False)
    role = Column(Enum(Role), nullable=False)
    status = Column(Enum(UserStatus), default=UserStatus.ACTIVE, nullable=False)
    college_scope = Column(String(100), nullable=True)  # For college presidents
    college_id = Column(Integer, ForeignKey("colleges.id"), nullable=True)  # For college presidents
    is_college_president = Column(Boolean, default=False, nullable=False)
    is_university_president = Column(Boolean, default=False, nullable=False)
    activation_token = Column(String(255), nullable=True, unique=True)
    activation_token_expires = Column(DateTime, nullable=True)
    password_hash = Column(String(255), nullable=False)
    temporary_password = Column(String(50), nullable=True)
    must_change_password = Column(Boolean, default=True, nullable=False)
    first_login = Column(Boolean, default=False, nullable=False)
    totp_secret = Column(String(255), nullable=True)
    totp_enabled = Column(Boolean, default=False, nullable=False)
    recovery_codes = Column(String(255), nullable=True)  # JSON string of recovery codes
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = Column(DateTime, nullable=True)

    # Relationships
    colleges = relationship("College", back_populates="presidents")
    faculty_assignments = relationship("FacultyAssignment", back_populates="faculty")
    student_enrollments = relationship("Enrollment", back_populates="student")
    attendance_sessions = relationship("AttendanceSession", back_populates="student")
    complaints = relationship("Complaint", back_populates="student")
    profile = relationship("UserProfile", back_populates="user", uselist=False)

    def set_temporary_password(self, password: str):
        self.temporary_password = password
        self.must_change_password = True

    def set_must_change_password(self, must_change: bool = True):
        self.must_change_password = must_change

    def set_first_login(self, first_login: bool = True):
        self.first_login = first_login

    def set_totp(self, secret: str, enabled: bool = True):
        self.totp_secret = secret
        self.totp_enabled = enabled

    def set_recovery_codes(self, codes_json: str):
        self.recovery_codes = codes_json


class College(Base):
    __tablename__ = "colleges"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    president_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    president = relationship("User", remote_side=[User.id])
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    code = Column(String(50), nullable=False, unique=True)
    description = Column(String(1000), nullable=True)
    credits = Column(Integer, default=3, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class Section(Base):
    __tablename__ = "sections"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    name = Column(String(50), nullable=False)
    term = Column(String(50), nullable=False)  # e.g., "Fall 2026"
    year = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    __table_args__ = (UniqueConstraint("course_id", "name", "term", "year", name="uq_section"),)

    course = relationship("Course", back_populates="sections")


class TimetableMeeting(Base):
    __tablename__ = "timetable_meetings"

    id = Column(Integer, primary_key=True, index=True)
    section_id = Column(Integer, ForeignKey("sections.id"), nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    location = Column(String(100), nullable=True)
    instructor_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    section = relationship("Section", back_populates="timetable_meetings")
    instructor = relationship("User", back_populates="assigned_sections")
    students = relationship("Enrollment", back_populates="timetable_meeting")


class Enrollment(Base):
    __tablename__ = "enrollments"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    section_id = Column(Integer, ForeignKey("sections.id"), nullable=False)
    enrollment_status = Column(Enum(UserStatus), default=UserStatus.ACTIVE, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    student = relationship("User", back_populates="enrollments")
    section = relationship("Section", back_populates="enrollments")
    timetable_meeting = relationship("TimetableMeeting", back_populates="students")


class FacultyAssignment(Base):
    __tablename__ = "faculty_assignments"

    id = Column(Integer, primary_key=True, index=True)
    faculty_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    section_id = Column(Integer, ForeignKey("sections.id"), nullable=False)
    role = Column(String(20), default="instructor", nullable=False)
    assigned_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    faculty = relationship("User", back_populates="assigned_sections")
    section = relationship("Section", back_populates="faculty_assignments")


class AttendanceSession(Base):
    __tablename__ = "attendance_sessions"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("timetable_meetings.id"), nullable=False)
    instructor_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    qr_token = Column(String(255), nullable=False, unique=True)
    is_active = Column(Boolean, default=True, nullable=False)
    status = Column(Enum(UserStatus), default=UserStatus.OPEN, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    closed_at = Column(DateTime, nullable=True)
    audit_log = Column(String(1000), nullable=True)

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
    status = Column(Enum(UserStatus), default=UserStatus.PENDING_REVIEW, nullable=False)
    instructor_review = Column(String(1000), nullable=True)
    approved_at = Column(DateTime, nullable=True)
    audit_log = Column(String(1000), nullable=True)

    attendance_session = relationship("CheckIn", back_populates="attendance_session")
    student = relationship("User", back_populates="check_ins")
