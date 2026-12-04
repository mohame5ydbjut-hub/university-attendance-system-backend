from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    phone = Column(String(20), nullable=True)
    emergency_contact = Column(String(200), nullable=True)
    address = Column(String(500), nullable=True)
    photo_url = Column(String(500), nullable=True)
    bio = Column(String(1000), nullable=True)

    user = relationship("User", back_populates="profile", uselist=False)