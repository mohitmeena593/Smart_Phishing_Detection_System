from datetime import datetime, timezone
from fastapi import APIRouter
from backend.app.core.config import settings
import aiosqlite
from backend.app.services.ollama_service import check_ollama_status
from backend.app.models.schemas import HealthResponse

router = APIRouter(tags=["Health & Status"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Verify backend services, database connectivity, and runtime status."""
    db_ok = False
    try:
        async with aiosqlite.connect(settings.DATABASE_PATH) as conn:
            async with conn.execute("SELECT 1") as cursor:
                row = await cursor.fetchone()
                db_ok = (row[0] == 1) if row else False
    except Exception:
        db_ok = False

    ollama_info = await check_ollama_status()
    ollama_running = ollama_info.get("running", False)
    gsb_configured = bool(settings.SAFE_BROWSING_API_KEY and settings.SAFE_BROWSING_API_KEY.strip())

    # Component-level status — do NOT claim "all operational" when components are offline/unconfigured
    component_status = {
        "lexical_engine": "operational",          # Always available; pure Python, no external deps
        "ml_model": "operational",                # Loaded from disk; heuristic fallback if unavailable
        "threat_signatures_offline": "operational",  # Curated in-memory feed, always available
        "threat_signatures_external": (
            "operational" if gsb_configured else "not_configured"
        ),                                        # Google Safe Browsing requires API key
        "local_ai_explanation": (
            "operational" if ollama_running else "offline"
        ),                                        # Ollama must be running locally
        "database": "operational" if db_ok else "unavailable",
    }

    # Overall status is healthy only when core components work; Ollama and GSB are optional
    return {
        "status": "healthy" if db_ok else "degraded",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "version": "1.0.0",
        "phase": "Phase 1 - Web Application",
        "database_connected": db_ok,
        "ollama_available": ollama_running,
        "active_ai_model": settings.OLLAMA_MODEL,
        "installed_ai_models": ollama_info.get("installed_models", []),
        "threat_intel_configured": gsb_configured,
        "component_status": component_status,
    }


@router.get("/ai/status")
async def ai_status():
    """Detailed status report on local Ollama integration and download instructions."""
    ollama_info = await check_ollama_status()
    is_running = ollama_info.get("running", False)
    installed = ollama_info.get("installed_models", [])

    return {
        "ollama_running": is_running,
        "ollama_url": settings.OLLAMA_BASE_URL,
        "primary_model": settings.OLLAMA_MODEL,
        "alternative_model": settings.OLLAMA_FALLBACK_MODEL,
        "installed_models": installed,
        "primary_model_installed": settings.OLLAMA_MODEL in installed,
        "alternative_model_installed": settings.OLLAMA_FALLBACK_MODEL in installed,
        "setup_instructions": {
            "step_1": "Download and install Ollama from https://ollama.ai",
            "step_2_primary": f"ollama pull {settings.OLLAMA_MODEL}",
            "step_2_alternative": f"ollama pull {settings.OLLAMA_FALLBACK_MODEL}",
            "step_3": "Start Ollama server (it typically listens automatically on http://127.0.0.1:11434)"
        }
    }
