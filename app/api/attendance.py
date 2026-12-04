from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.attendance import AttendanceSession, CheckIn
from app.models.timetable import TimetableMeeting
from app.models.user import User
from app.core.config import settings
from app.core.security import Security
from app.schemas.attendance import AttendanceSessionResponse, CheckInRequest, CheckInResponse
from app.services.attendance import AttendanceService

router = APIRouter(prefix="/attendance", tags=["attendance"])

@router.post("/", response_model=AttendanceSessionResponse)
def create_attendance_session(
    meeting_id: int,
    db: Session = Depends(get_db)
):
    """Create a new attendance session for a timetable meeting"""
    meeting = db.query(TimetableMeeting).get(meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    # Generate QR token (15-second validity)
    import secrets
    import pyotp
    secret = pyotp.random_base32()
    qr_token = secrets.token_urlsafe(16)  # Generate random token

    session = AttendanceSession(
        meeting_id=meeting_id,
        instructor_id=meeting.instructor_id,
        qr_token=qr_token,
        is_active=True,
        status=AttendanceStatus.OPEN,
        created_at=datetime.utcnow()
    )

    db.add(session)
    db.commit()
    db.refresh(session)

    return AttendanceSessionResponse.from_orm(session)

@router.post("/check-in", response_model=CheckInResponse)
def check_in_student(
    request: CheckInRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(AuthService.get_current_user)
):
    """Student check-in for attendance session"""
    # Find attendance session by QR token
    session = db.query(AttendanceSession).filter(
        AttendanceSession.qr_token == current_user.totp_token
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Attendance session not found or invalid")

    if not session.is_active:
        raise HTTPException(status_code=400, detail="Attendance session is not active")

    # Check if student is enrolled in this section
    enrollment = db.query(Enrollment).filter(
        Enrollment.student_id == current_user.id,
        Enrollment.section_id == session.meeting.section_id
    ).first()

    if not enrollment:
        raise HTTPException(status_code=403, detail="Not enrolled in this section")

    # Check geofence
    geofence_valid = False
    if settings.geofence_enabled:
        # In production, validate against actual geofence polygon
        geofence_valid = True  # Placeholder for actual geofence validation

    # Create check-in record
    check_in = CheckIn(
        attendance_session_id=session.id,
        student_id=current_user.id,
        timestamp=datetime.utcnow(),
        location_lat=request.location_lat,
        location_lng=request.location_lng,
        geofence_valid=geofence_valid,
        status=UserStatus.PENDING_REVIEW
    )

    db.add(check_in)
    db.commit()
    db.refresh(check_in)

    return CheckInResponse.from_orm(check_in)