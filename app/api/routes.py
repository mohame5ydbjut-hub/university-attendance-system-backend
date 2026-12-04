from fastapi import APIRouter

router = APIRouter()

# Main router will include all API endpoints
main_router = APIRouter()

# Import routers for different sections
from . import auth, attendance, roles, complaints, admin

# Register routers
main_router.include_router(auth.router, prefix="/auth")
main_router.include_router(attendance.router, prefix="/attendance")
main_router.include_router(roles.router, prefix="/roles")
main_router.include_router(complaints.router, prefix="/complaints")
main_router.include_router(admin.router, prefix="/admin")

app = APIRouter()