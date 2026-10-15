import asyncio
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.core.database import init_db, clear_all_history


@pytest.fixture(autouse=True)
def setup_teardown_db():
    asyncio.run(init_db())
    yield
    asyncio.run(clear_all_history())


def test_health_endpoint():
    with TestClient(app) as client:
        resp = client.get("/api/v1/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["database_connected"] is True
        assert "version" in data


def test_scan_url_api_legitimate():
    with TestClient(app) as client:
        resp = client.post("/api/v1/scan/url", json={
            "url": "https://www.google.com",
            "deep_check": False
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["risk_level"] in ("Low", "Medium")
        assert "scan_id" in data
        assert "layers" in data


def test_scan_url_ssrf_block():
    with TestClient(app) as client:
        resp = client.post("/api/v1/scan/url", json={
            "url": "http://127.0.0.1:8080/internal",
            "deep_check": False
        })
        assert resp.status_code == 400
        assert "SSRF" in resp.json()["detail"]


def test_scan_history_and_stats():
    with TestClient(app) as client:
        # Perform a scan
        client.post("/api/v1/scan/url", json={"url": "https://www.wikipedia.org", "deep_check": False})
        
        # Check history
        h_resp = client.get("/api/v1/history")
        assert h_resp.status_code == 200
        history = h_resp.json()
        assert len(history) >= 1
        assert "scan_type" in history[0]

        # Check stats
        s_resp = client.get("/api/v1/history/stats")
        assert s_resp.status_code == 200
        stats = s_resp.json()
        assert stats["total_scans"] >= 1
        assert "risk_distribution" in stats

        # Clear history
        d_resp = client.delete("/api/v1/history")
        assert d_resp.status_code == 200
        assert d_resp.json()["cleared_records"] >= 1
