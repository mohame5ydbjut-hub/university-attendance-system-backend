from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.demo_store import ensure_schema, health as db_health
from .api import routers

app = FastAPI(title="Benha University Attendance Demo", version="0.1.0-demo")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.allowed_origins.split(",") if origin.strip()],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)
app.include_router(routers.main_router, prefix="/api")


@app.on_event("startup")
def startup() -> None:
    ensure_schema()


@app.get("/health", tags=["system"])
def health():
    try:
        db_health()
        return {"status": "ok", "environment": "demo", "database": "reachable"}
    except Exception:
        return {"status": "degraded", "environment": "demo", "database": "unavailable"}
