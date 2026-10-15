import aiosqlite
import json
import os
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from backend.app.core.config import settings

DB_FILE = settings.DATABASE_PATH


async def init_db() -> None:
    """Initialize database tables and indexes."""
    async with aiosqlite.connect(DB_FILE) as conn:
        conn.row_factory = aiosqlite.Row
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS scan_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scan_id TEXT UNIQUE NOT NULL,
                scan_type TEXT NOT NULL,
                target_preview TEXT NOT NULL,
                risk_level TEXT NOT NULL,
                risk_score REAL NOT NULL,
                verdict TEXT NOT NULL,
                indicators_count INTEGER NOT NULL DEFAULT 0,
                summary TEXT,
                details_json TEXT,
                created_at TEXT NOT NULL,
                is_masked INTEGER NOT NULL DEFAULT 1
            )
        """)
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_scan_type ON scan_records(scan_type)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_risk_level ON scan_records(risk_level)")
        await conn.execute("CREATE INDEX IF NOT EXISTS idx_created_at ON scan_records(created_at)")
        await conn.commit()


async def save_scan_record(
    scan_id: str,
    scan_type: str,
    target_preview: str,
    risk_level: str,
    risk_score: float,
    verdict: str,
    indicators_count: int,
    summary: str,
    details: Dict[str, Any],
    is_masked: bool = True
) -> str:
    """Insert a new scan result record with privacy masking."""
    now_iso = datetime.now(timezone.utc).isoformat()
    async with aiosqlite.connect(DB_FILE) as conn:
        conn.row_factory = aiosqlite.Row
        await conn.execute("""
            INSERT INTO scan_records (
                scan_id, scan_type, target_preview, risk_level, risk_score,
                verdict, indicators_count, summary, details_json, created_at, is_masked
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            scan_id,
            scan_type,
            target_preview,
            risk_level,
            risk_score,
            verdict,
            indicators_count,
            summary,
            json.dumps(details),
            now_iso,
            1 if is_masked else 0
        ))
        await conn.commit()
    return scan_id


async def get_scan_history(
    limit: int = 50,
    offset: int = 0,
    scan_type: Optional[str] = None,
    risk_level: Optional[str] = None,
    search: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Retrieve scan history with pagination, filters, and search."""
    query = "SELECT * FROM scan_records WHERE 1=1"
    params: List[Any] = []

    if scan_type and scan_type.lower() != "all":
        query += " AND scan_type = ?"
        params.append(scan_type.lower())

    if risk_level and risk_level.lower() != "all":
        query += " AND LOWER(risk_level) = ?"
        params.append(risk_level.lower())

    if search:
        query += " AND (target_preview LIKE ? OR summary LIKE ?)"
        wildcard = f"%{search}%"
        params.extend([wildcard, wildcard])

    query += " ORDER BY id DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    async with aiosqlite.connect(DB_FILE) as conn:
        conn.row_factory = aiosqlite.Row
        async with conn.execute(query, params) as cursor:
            rows = await cursor.fetchall()
            results = []
            for row in rows:
                item = dict(row)
                if item.get("details_json"):
                    try:
                        item["details"] = json.loads(item["details_json"])
                    except Exception:
                        item["details"] = {}
                results.append(item)
            return results


async def get_history_statistics() -> Dict[str, Any]:
    """Calculate aggregated stats strictly based on real stored database records."""
    async with aiosqlite.connect(DB_FILE) as conn:
        conn.row_factory = aiosqlite.Row
        async with conn.execute("SELECT COUNT(*) as total FROM scan_records") as cursor:
            row = await cursor.fetchone()
            total_scans = row["total"] if row else 0

        async with conn.execute("""
            SELECT risk_level, COUNT(*) as count 
            FROM scan_records 
            GROUP BY risk_level
        """) as cursor:
            risk_rows = await cursor.fetchall()
            risk_distribution = {
                "Low": 0,
                "Medium": 0,
                "High": 0,
                "Critical": 0,
                "Inconclusive": 0
            }
            for r in risk_rows:
                lvl = r["risk_level"].capitalize()
                if lvl in risk_distribution:
                    risk_distribution[lvl] = r["count"]

        async with conn.execute("""
            SELECT scan_type, COUNT(*) as count 
            FROM scan_records 
            GROUP BY scan_type
        """) as cursor:
            type_rows = await cursor.fetchall()
            type_distribution = {}
            for t in type_rows:
                type_distribution[t["scan_type"]] = t["count"]

        return {
            "total_scans": total_scans,
            "risk_distribution": risk_distribution,
            "type_distribution": type_distribution
        }


async def clear_all_history() -> int:
    """Clear all stored scan history for privacy."""
    async with aiosqlite.connect(DB_FILE) as conn:
        conn.row_factory = aiosqlite.Row
        cursor = await conn.execute("DELETE FROM scan_records")
        deleted_count = cursor.rowcount
        await conn.commit()
        return deleted_count
