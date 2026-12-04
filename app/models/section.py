from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base
from datetime import datetime


class Section(Base):
    __tablename__ = "sections"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    name = Column(String(50), nullable=False)
    term = Column(String(50), nullable=False)
    year = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    __table_args__ = (UniqueConstraint("course_id", "name", "term", "year", name="uq_section"),)

    course = relationship("Course", back_populates="sections")
    timetable_meetings = relationship("TimetableMeeting", back_populates="section")
    faculty_assignments = relationship("FacultyAssignment", back_populates="section")
    enrollments = relationship("Enrollment", back_populates="section")