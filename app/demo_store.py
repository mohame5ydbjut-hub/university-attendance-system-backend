"""Small, isolated staging store used only by the review/demo environment.

This intentionally does not replace the product's unfinished domain models. It gives
reviewers a repeatable, fictional dataset without touching a production database.
"""
from datetime import datetime, timedelta
from sqlalchemy import Boolean, Column, DateTime, Integer, MetaData, String, Table, Text, create_engine, delete, select
from sqlalchemy.engine import Engine
from app.core.config import settings
from app.core.security import Security

metadata = MetaData()

demo_users = Table(
    "demo_users", metadata,
    Column("id", Integer, primary_key=True),
    Column("email", String(255), unique=True, nullable=False),
    Column("name", String(120), nullable=False),
    Column("role", String(40), nullable=False),
    Column("password_hash", String(255), nullable=False),
    Column("active", Boolean, nullable=False, default=True),
)
demo_courses = Table(
    "demo_courses", metadata,
    Column("id", Integer, primary_key=True),
    Column("code", String(30), unique=True, nullable=False),
    Column("name", String(150), nullable=False),
    Column("instructor", String(120), nullable=False),
)
demo_schedules = Table(
    "demo_schedules", metadata,
    Column("id", Integer, primary_key=True),
    Column("course_id", Integer, nullable=False),
    Column("day", String(30), nullable=False),
    Column("time", String(40), nullable=False),
    Column("location", String(100), nullable=False),
)
demo_attendance = Table(
    "demo_attendance", metadata,
    Column("id", Integer, primary_key=True),
    Column("student_email", String(255), nullable=False),
    Column("course_code", String(30), nullable=False),
    Column("status", String(30), nullable=False),
    Column("recorded_at", DateTime, nullable=False),
)
demo_complaints = Table(
    "demo_complaints", metadata,
    Column("id", Integer, primary_key=True),
    Column("student_email", String(255), nullable=False),
    Column("course_code", String(30), nullable=False),
    Column("title", String(200), nullable=False),
    Column("description", Text, nullable=False),
    Column("status", String(30), nullable=False),
)


def get_engine() -> Engine:
    kwargs = {"pool_pre_ping": True}
    if settings.database_url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
    else:
        # Do not let a temporarily unavailable hosted database block the
        # application process forever during Render's health check.
        kwargs["connect_args"] = {"connect_timeout": 10}
    return create_engine(settings.database_url, **kwargs)


def ensure_schema() -> None:
    metadata.create_all(get_engine())


def reset_and_seed() -> None:
    engine = get_engine()
    metadata.drop_all(engine)
    metadata.create_all(engine)
    now = datetime.utcnow()
    users = [
        {"email": "student.demo@university.test", "name": "سارة محمود (بيانات وهمية)", "role": "student", "password_hash": Security.get_password_hash("DemoStudent!2026"), "active": True},
        {"email": "faculty.demo@university.test", "name": "د. أحمد علي (بيانات وهمية)", "role": "faculty", "password_hash": Security.get_password_hash("DemoFaculty!2026"), "active": True},
        {"email": "college.demo@university.test", "name": "أ. مها حسن (بيانات وهمية)", "role": "college_president", "password_hash": Security.get_password_hash("DemoCollege!2026"), "active": True},
        {"email": "university.demo@university.test", "name": "أ. سامي إبراهيم (بيانات وهمية)", "role": "university_president", "password_hash": Security.get_password_hash("DemoUniversity!2026"), "active": True},
    ]
    courses = [
        {"code": "CS-DEMO-101", "name": "البرمجة المتقدمة — عرض تجريبي", "instructor": "د. أحمد علي (بيانات وهمية)"},
        {"code": "IS-DEMO-204", "name": "نظم المعلومات — عرض تجريبي", "instructor": "د. أحمد علي (بيانات وهمية)"},
    ]
    with engine.begin() as conn:
        conn.execute(demo_users.insert(), users)
        conn.execute(demo_courses.insert(), courses)
        conn.execute(demo_schedules.insert(), [
            {"course_id": 1, "day": "الأحد", "time": "10:00 ص — 12:00 م", "location": "مدرج Demo 3"},
            {"course_id": 2, "day": "الثلاثاء", "time": "12:00 م — 02:00 م", "location": "معمل Demo 2"},
        ])
        conn.execute(demo_attendance.insert(), [
            {"student_email": users[0]["email"], "course_code": "CS-DEMO-101", "status": "approved", "recorded_at": now - timedelta(days=1)},
            {"student_email": users[0]["email"], "course_code": "IS-DEMO-204", "status": "pending_review", "recorded_at": now},
        ])
        conn.execute(demo_complaints.insert(), {
            "student_email": users[0]["email"], "course_code": "IS-DEMO-204",
            "title": "شكوى نموذجية للمراجعة", "description": "هذه شكوى وهمية مخصصة للعرض فقط.", "status": "pending",
        })


def authenticate(email: str, password: str):
    with get_engine().connect() as conn:
        row = conn.execute(select(demo_users).where(demo_users.c.email == email, demo_users.c.active.is_(True))).mappings().first()
    if not row or not Security.verify_password(password, row["password_hash"]):
        return None
    return dict(row)


def health() -> bool:
    with get_engine().connect() as conn:
        conn.execute(select(1))
    return True
