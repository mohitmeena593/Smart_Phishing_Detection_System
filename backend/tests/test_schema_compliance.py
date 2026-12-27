"""
Schema compliance tests: verify that all three scan endpoints (URL, message, email)
return a fully-populated ScanResponse-compatible payload.

Also covers:
- Empty subject rejected with 422 (Fix 5: min_length=1 on EmailScanRequest.subject)
- Message and email endpoints return `layers` field (Fix 3)
- Risk score consistency: same input → same output
- ML model fallback: mock load_model failure
- Malformed URL input validation (dangerous schemes)
"""
import asyncio
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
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

REQUIRED_LAYER_DETAIL_FIELDS = {"name", "status", "score_impact", "summary", "data"}


@pytest.fixture(autouse=True)
def db_setup():
    asyncio.run(init_db())
    yield
    asyncio.run(clear_all_history())


# ---------------------------------------------------------------------------
# URL endpoint schema
# ---------------------------------------------------------------------------

class TestUrlSchema:
    def test_url_response_has_all_required_fields(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/url", json={
                "url": "http://paypa1-secure-login.xyz/account",
                "deep_check": False
            })
        assert resp.status_code == 200
        data = resp.json()
        missing = REQUIRED_SCAN_FIELDS - set(data.keys())
        assert not missing, f"URL scan missing fields: {missing}"

    def test_url_layers_have_all_6_entries(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/url", json={
                "url": "http://paypa1-secure-login.xyz/account",
                "deep_check": False
            })
        layers = resp.json()["layers"]
        missing = REQUIRED_LAYER_KEYS - set(layers.keys())
        assert not missing, f"URL layers missing keys: {missing}"

    def test_url_each_layer_detail_has_required_fields(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/url", json={
                "url": "http://paypa1-secure-login.xyz/account",
                "deep_check": False
            })
        layers = resp.json()["layers"]
        for key in REQUIRED_LAYER_KEYS:
            detail = layers[key]
            missing = REQUIRED_LAYER_DETAIL_FIELDS - set(detail.keys())
            assert not missing, f"Layer '{key}' missing fields: {missing}"

    def test_url_risk_score_consistency(self):
        """Same URL twice must produce same risk_score (deterministic engine)."""
        with TestClient(app) as client:
            r1 = client.post("/api/v1/scan/url", json={"url": "http://evil-phish.tk/login", "deep_check": False})
            r2 = client.post("/api/v1/scan/url", json={"url": "http://evil-phish.tk/login", "deep_check": False})
        assert r1.status_code == 200
        assert r2.status_code == 200
        assert r1.json()["risk_score"] == r2.json()["risk_score"], "Risk score is non-deterministic!"
        assert r1.json()["verdict"] == r2.json()["verdict"], "Verdict is non-deterministic!"


# ---------------------------------------------------------------------------
# Message endpoint schema (Fix 3)
# ---------------------------------------------------------------------------

class TestMessageSchema:
    def test_message_response_has_all_required_fields(self):
        """Message scan now returns a full ScanResponse including layers."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/message", json={
                "content": "URGENT: Your HDFC bank account is blocked. Share OTP to verify: http://hdfc-verify.xyz"
            })
        assert resp.status_code == 200
        data = resp.json()
        missing = REQUIRED_SCAN_FIELDS - set(data.keys())
        assert not missing, f"Message scan missing fields: {missing}"

    def test_message_response_layers_all_present(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/message", json={
                "content": "You won a lottery! Claim reward: http://prize-claim.tk"
            })
        assert resp.status_code == 200
        layers = resp.json()["layers"]
        missing = REQUIRED_LAYER_KEYS - set(layers.keys())
        assert not missing, f"Message layers missing: {missing}"

    def test_message_scan_type_field(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/message", json={"content": "Hello, how are you?"})
        assert resp.json()["scan_type"] == "message"

    def test_message_empty_content_rejected(self):
        """min_length=1 on content means empty string must be rejected with 422."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/message", json={"content": ""})
        assert resp.status_code == 422

    def test_message_at_max_length_boundary(self):
        """20000-character message at the boundary must be accepted."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/message", json={"content": "A" * 20000})
        assert resp.status_code == 200

    def test_message_exceeds_max_length_rejected(self):
        """20001-character message must be rejected with 422."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/message", json={"content": "A" * 20001})
        assert resp.status_code == 422


# ---------------------------------------------------------------------------
# Email endpoint schema (Fix 3)
# ---------------------------------------------------------------------------

class TestEmailSchema:
    def test_email_response_has_all_required_fields(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/email", json={
                "subject": "Your account has been suspended",
                "sender": "noreply@gmail.com",
                "display_name": "PayPal Support",
                "body": "Click here to verify: http://paypal-secure.xyz/login"
            })
        assert resp.status_code == 200
        data = resp.json()
        missing = REQUIRED_SCAN_FIELDS - set(data.keys())
        assert not missing, f"Email scan missing fields: {missing}"

    def test_email_response_layers_all_present(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/email", json={
                "subject": "Password Expired",
                "sender": "admin@hotmail.com",
                "body": "Your mailbox quota is full. Verify now."
            })
        assert resp.status_code == 200
        layers = resp.json()["layers"]
        missing = REQUIRED_LAYER_KEYS - set(layers.keys())
        assert not missing, f"Email layers missing: {missing}"

    def test_email_scan_type_field(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/email", json={
                "subject": "Hello",
                "sender": "user@example.com",
                "body": "This is a normal email."
            })
        assert resp.json()["scan_type"] == "email"

    def test_email_empty_subject_rejected(self):
        """Fix 5: min_length=1 added to subject — empty string must yield 422."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/email", json={
                "subject": "",
                "sender": "user@example.com",
                "body": "Some body text."
            })
        assert resp.status_code == 422

    def test_email_unverified_checks_present(self):
        """When no raw_headers provided, unverified_checks should mention SPF/DKIM/DMARC."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/email", json={
                "subject": "Account Alert",
                "sender": "support@unknown.com",
                "body": "Please log in."
            })
        data = resp.json()
        unverified = data.get("unverified_checks", [])
        assert any("SPF" in s or "authentication" in s.lower() for s in unverified), (
            f"Expected authentication unverified note, got: {unverified}"
        )


# ---------------------------------------------------------------------------
# URL input validation — dangerous schemes
# ---------------------------------------------------------------------------

class TestUrlInputValidation:
    def test_javascript_scheme_rejected(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/url", json={"url": "javascript:alert(1)", "deep_check": False})
        assert resp.status_code == 400

    def test_file_scheme_rejected(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/url", json={"url": "file:///etc/passwd", "deep_check": False})
        assert resp.status_code == 400

    def test_ftp_scheme_rejected(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/url", json={"url": "ftp://files.example.com/data", "deep_check": False})
        assert resp.status_code == 400

    def test_data_uri_rejected(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/url", json={"url": "data:text/html,<h1>XSS</h1>", "deep_check": False})
        assert resp.status_code == 400

    def test_empty_url_rejected(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/url", json={"url": "", "deep_check": False})
        assert resp.status_code == 422


# ---------------------------------------------------------------------------
# ML model graceful fallback
# ---------------------------------------------------------------------------

class TestMLFallback:
    def test_ml_fallback_when_model_unavailable(self):
        """If model.joblib cannot be loaded, heuristic fallback must be used (no crash)."""
        with patch("backend.app.services.ml_detector.load_model", return_value=(None, None)):
            with TestClient(app) as client:
                resp = client.post("/api/v1/scan/url", json={
                    "url": "http://paypal-login-secure.tk",
                    "deep_check": False
                })
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data["risk_score"], (int, float))
        assert 0.0 <= data["risk_score"] <= 100.0
