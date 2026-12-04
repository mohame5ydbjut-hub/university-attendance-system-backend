from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class AttendanceStatus(str, Enum):
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    ABSENT = "absent"
    REJECTED = "rejected"
    CLOSED = "closed"


class AttendanceSessionResponse(BaseModel):
    id: int
    meeting_id: int
    instructor_id: int
    qr_token: str
    is_active: bool
    status: AttendanceStatus
    created_at: datetime
    closed_at: datetime | None = None
    audit_log: str | None = None


class CheckInRequest(BaseModel):
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    location_lat: str = Field(None, max_length=50)
    location_lng: str = Field(None, max_length=50)
    geofence_valid: bool = Field(False)


class CheckInResponse(BaseModel):
    id: int
    timestamp: datetime
    location_lat: str | None = None
    location_lng: str | None = None
    geofence_valid: bool
    status: str  # PENDING_REVIEW, APPROVED, ABSENT, REJECTED
    instructor_review: str | None = None
    approved_at: datetime | None = None