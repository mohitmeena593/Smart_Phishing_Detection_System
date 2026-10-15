from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Query
from backend.app.core.database import get_scan_history, get_history_statistics, clear_all_history

router = APIRouter(prefix="/history", tags=["Scan History"])


@router.get("", response_model=List[Dict[str, Any]])
async def list_history(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    scan_type: Optional[str] = Query(None, description="Filter by scan type: url, message, email"),
    risk_level: Optional[str] = Query(None, description="Filter by risk level: Low, Medium, High, Critical, Inconclusive"),
    search: Optional[str] = Query(None, description="Keyword search in target preview or summary")
):
    """Retrieve persistent scan history with search and privacy filtering."""
    return await get_scan_history(
        limit=limit,
        offset=offset,
        scan_type=scan_type,
        risk_level=risk_level,
        search=search
    )


@router.get("/stats")
async def history_stats():
    """Retrieve aggregated stats strictly calculated from real stored scan records."""
    return await get_history_statistics()


@router.delete("")
async def delete_history():
    """Delete all stored scan history for privacy."""
    deleted_count = await clear_all_history()
    return {"status": "success", "cleared_records": deleted_count, "message": "Scan history cleared successfully."}
