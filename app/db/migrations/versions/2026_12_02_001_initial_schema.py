"""Initial schema migration

Revision ID: 2026_12_02_001_initial_schema
Revises:
Create Date: 2026-12-02 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from app.db.session import Base
import datetime


def upgrade():
    # Create tables
    op.create_table('colleges',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('president_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['president_id'], ['users.id'], )
    )

    op.create_table('courses',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('code', sa.String(length=50), nullable=False),
        sa.Column('description', sa.String(length=1000), nullable=True),
        sa.Column('credits', sa.Integer(), nullable=False, server_default='3'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False)
    )

    op.create_table('sections',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('course_id', sa.Integer(), sa.ForeignKey('courses.id'), nullable=False),
        sa.Column('name', sa.String(length=50), nullable=False),
        sa.Column('term', sa.String(length=50), nullable=False),
        sa.Column('year', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.UniqueConstraint('course_id', 'name', 'term', 'year', name='uq_section')
    )

    op.create_table('timetable_meetings',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('section_id', sa.Integer(), sa.ForeignKey('sections.id'), nullable=False),
        sa.Column('start_time', sa.DateTime(), nullable=False),
        sa.Column('end_time', sa.DateTime(), nullable=False),
        sa.Column('location', sa.String(length=100), nullable=True),
        sa.Column('instructor_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False)
    )

    op.create_table('enrollments',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('student_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('section_id', sa.Integer(), sa.ForeignKey('sections.id'), nullable=False),
        sa.Column('enrollment_status', sa.String(length=20), nullable=False, server_default='active'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False)
    )

    op.create_table('faculty_assignments',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('faculty_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('section_id', sa.Integer(), sa.ForeignKey('sections.id'), nullable=False),
        sa.Column('role', sa.String(length=20), nullable=False, server_default='instructor'),
        sa.Column('assigned_at', sa.DateTime(), nullable=False)
    )

    op.create_table('attendance_sessions',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('meeting_id', sa.Integer(), sa.ForeignKey('timetable_meetings.id'), nullable=False),
        sa.Column('instructor_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('qr_token', sa.String(length=255), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='open'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('closed_at', sa.DateTime(), nullable=True),
        sa.Column('audit_log', sa.String(length=1000), nullable=True)
    )

    op.create_table('check_ins',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('attendance_session_id', sa.Integer(), sa.ForeignKey('attendance_sessions.id'), nullable=False),
        sa.Column('student_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('timestamp', sa.DateTime(), nullable=False),
        sa.Column('location_lat', sa.String(length=50), nullable=True),
        sa.Column('location_lng', sa.String(length=50), nullable=True),
        sa.Column('geofence_valid', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='pending_review'),
        sa.Column('instructor_review', sa.String(length=1000), nullable=True),
        sa.Column('approved_at', sa.DateTime(), nullable=True),
        sa.Column('audit_log', sa.String(length=1000), nullable=True)
    )

    op.create_table('complaints',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('student_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('course_id', sa.Integer(), sa.ForeignKey('courses.id'), nullable=False),
        sa.Column('section_id', sa.Integer(), sa.ForeignKey('sections.id'), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.String(length=1000), nullable=False),
        sa.Column('category', sa.String(length=50), nullable=False),
        sa.Column('subject', sa.String(length=200), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='pending'),
        sa.Column('escalated_to', sa.Integer(), nullable=True),
        sa.Column('escalation_history', sa.String(length=2000), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False)
    )

    op.create_table('user_profiles',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False, unique=True),
        sa.Column('phone', sa.String(length=20), nullable=True),
        sa.Column('emergency_contact', sa.String(length=200), nullable=True),
        sa.Column('address', sa.String(length=500), nullable=True),
        sa.Column('photo_url', sa.String(length=500), nullable=True),
        sa.Column('bio', sa.String(length=1000), nullable=True)
    )

    # Add foreign key relationships
    op.create_foreign_key('fk_college_president', 'colleges', 'users', ['president_id'], ['id'])
    op.create_foreign_key('fk_section_course', 'sections', 'courses', ['course_id'], ['id'])
    op.create_foreign_key('fk_timetable_section', 'timetable_meetings', 'sections', ['section_id'], ['id'])
    op.create_foreign_key('fk_timetable_instructor', 'timetable_meetings', 'users', ['instructor_id'], ['id'])
    op.create_foreign_key('fk_enrollment_student', 'enrollments', 'users', ['student_id'], ['id'])
    op.create_foreign_key('fk_enrollment_section', 'enrollments', 'sections', ['section_id'], ['id'])
    op.create_foreign_key('fk_timetable_meeting_student', 'enrollments', 'timetable_meetings', ['section_id'], ['id'])
    op.create_foreign_key('fk_checkin_session', 'check_ins', 'attendance_sessions', ['attendance_session_id'], ['id'])
    op.create_foreign_key('fk_checkin_student', 'check_ins', 'users', ['student_id'], ['id'])
    op.create_foreign_key('fk_complaint_student', 'complaints', 'users', ['student_id'], ['id'])
    op.create_foreign_key('fk_complaint_course', 'complaints', 'courses', ['course_id'], ['id'])
    op.create_foreign_key('fk_complaint_section', 'complaints', 'sections', ['section_id'], ['id'])