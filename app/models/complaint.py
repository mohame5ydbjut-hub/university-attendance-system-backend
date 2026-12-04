from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base
from datetime import datetime


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    section_id = Column(Integer, ForeignKey("sections.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(String(1000), nullable=False)
    category = Column(String(50), nullable=False)  # e.g., "course_issue", "attendance", "general"
    subject = Column(String(200), nullable=True)  # e.g., course name
    status = Column(String(20), default="pending", nullable=False)  # pending, in_progress, resolved, escalated, closed
    escalated_to = Column(Integer, ForeignKey("users.id"), nullable=True)  # University president
    escalation_history = Column(String(2000), nullable=True)  # JSON string of status changes
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    student = relationship("User", back_populates="complaints")
    course = relationship("Course", back_populates="complaints")
    section = relationship("Section", back_populates="complaints")