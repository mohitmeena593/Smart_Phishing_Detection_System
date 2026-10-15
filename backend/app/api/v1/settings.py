from fastapi import APIRouter
from backend.app.core.config import settings
from backend.app.models.schemas import SettingsUpdateRequest
from backend.app.services.ollama_service import check_ollama_status

router = APIRouter(prefix="/settings", tags=["System Settings"])


@router.get("")
async def get_system_settings():
    """Retrieve active system and AI configuration."""
    ollama_info = await check_ollama_status()
    return {
        "ollama_base_url": settings.OLLAMA_BASE_URL,
        "active_ollama_model": settings.OLLAMA_MODEL,
        "fallback_ollama_model": settings.OLLAMA_FALLBACK_MODEL,
        "ollama_running": ollama_info.get("running", False),
        "installed_models": ollama_info.get("installed_models", []),
        "threat_intel_configured": bool(settings.SAFE_BROWSING_API_KEY and settings.SAFE_BROWSING_API_KEY.strip()),
        "mask_history": settings.MASK_PRIVATE_DATA_IN_HISTORY
    }


@router.post("")
async def update_system_settings(update: SettingsUpdateRequest):
    """Update runtime settings such as active Ollama model or privacy preferences."""
    if update.ollama_model:
        settings.OLLAMA_MODEL = update.ollama_model.strip()
    if update.ollama_base_url:
        settings.OLLAMA_BASE_URL = update.ollama_base_url.strip()
    if update.mask_history is not None:
        settings.MASK_PRIVATE_DATA_IN_HISTORY = update.mask_history

    return {
        "status": "success",
        "active_ollama_model": settings.OLLAMA_MODEL,
        "ollama_base_url": settings.OLLAMA_BASE_URL,
        "mask_history": settings.MASK_PRIVATE_DATA_IN_HISTORY
    }
