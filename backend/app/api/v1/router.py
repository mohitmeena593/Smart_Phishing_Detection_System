from fastapi import APIRouter
from backend.app.api.v1.scan import router as scan_router
from backend.app.api.v1.history import router as history_router
from backend.app.api.v1.settings import router as settings_router
from backend.app.api.v1.health import router as health_router

api_v1_router = APIRouter(prefix="/api/v1")

api_v1_router.include_router(scan_router)
api_v1_router.include_router(history_router)
api_v1_router.include_router(settings_router)
api_v1_router.include_router(health_router)
