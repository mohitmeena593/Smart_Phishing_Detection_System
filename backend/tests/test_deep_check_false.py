"""
Tests for the deep_check=False code path.

Regression coverage for the UnboundLocalError bug where l2_unverified was
referenced before assignment when deep_check=False.
"""
import asyncio
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.core.database import init_db, clear_all_history

REQUIRED_SCAN_FIELDS = {
    "scan_id", "scan_type", "target_preview", "risk_level",
    "risk_score", "verdict", "indicators", "unverified_checks",
    "ai_explanation", "ai_available", "ai_model",
    "recommended_actions", "layers", "created_at"
}

REQUIRED_LAYER_KEYS = {
    "layer1_lexical", "layer2_security", "layer3_ml",
    "layer4_threat_intel", "layer5_risk_engine", "layer6_ai_explanation"
}


@pytest.fixture(autouse=True)
def db_setup():
    asyncio.run(init_db())
    yield
    asyncio.run(clear_all_history())


def test_url_scan_deep_check_false_no_error():
    """deep_check=False must not raise UnboundLocalError and must return 200."""
    with TestClient(app) as client:
        resp = client.post("/api/v1/scan/url", json={
            "url": "https://www.example.com",
            "deep_check": False
        })
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"


def test_url_scan_deep_check_false_schema_complete():
    """Response with deep_check=False must include all ScanResponse fields."""
    with TestClient(app) as client:
        resp = client.post("/api/v1/scan/url", json={
            "url": "https://www.wikipedia.org",
            "deep_check": False
        })
    assert resp.status_code == 200
    data = resp.json()
    missing = REQUIRED_SCAN_FIELDS - set(data.keys())
    assert not missing, f"Missing fields in deep_check=False response: {missing}"


def test_url_scan_deep_check_false_has_layers():
    """Response must contain all 6 layers even when network checks are skipped."""
    with TestClient(app) as client:
        resp = client.post("/api/v1/scan/url", json={
            "url": "https://www.wikipedia.org",
            "deep_check": False
        })
    data = resp.json()
    assert "layers" in data
    layers = data["layers"]
    missing = REQUIRED_LAYER_KEYS - set(layers.keys())
    assert not missing, f"Missing layer keys: {missing}"


def test_url_scan_deep_check_false_unverified_note():
    """unverified_checks must note that network verification was skipped."""
    with TestClient(app) as client:
        resp = client.post("/api/v1/scan/url", json={
            "url": "https://www.wikipedia.org",
            "deep_check": False
        })
    data = resp.json()
    unverified = data.get("unverified_checks", [])
    assert any("skipped" in s.lower() for s in unverified), (
        f"Expected 'skipped' note in unverified_checks, got: {unverified}"
    )


def test_url_scan_deep_check_true_also_returns_all_fields():
    """Sanity: deep_check=True still returns all required fields."""
    with TestClient(app) as client:
        resp = client.post("/api/v1/scan/url", json={
            "url": "https://www.example.com",
            "deep_check": True
        })
    assert resp.status_code == 200
    data = resp.json()
    missing = REQUIRED_SCAN_FIELDS - set(data.keys())
    assert not missing, f"Missing fields in deep_check=True response: {missing}"
