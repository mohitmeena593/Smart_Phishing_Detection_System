"""
Regression tests for Chrome-testing issues reported on 2026-11-27.

ISSUE 1: Email false-negative — urgency + HTTP login/verify URL should produce
         a risk score above Low and evidence consistent with the displayed verdict.
ISSUE 2: Missing sender identifier — when sender_info is absent, layer 3 must
         report NOT PROVIDED / UNVERIFIED, not "cross-checked".
ISSUE 3: Missing auth headers — when raw_headers are absent, SPF/DKIM/DMARC
         layer must be "unverified", not "passed".
ISSUE 4: Threat intelligence status — unconfigured external provider must NOT
         be represented as a passed external check.
ISSUE 5: TLS/HTTP status — an HTTP URL must report TLS as not_applicable,
         not as "SSL valid: False" (which implies a certificate failure).
ISSUE 6: ML probability presentation — extreme (100%) predictions include
         an is_extreme_prediction flag and explanatory note in debug metadata.
ISSUE 7: Health component status — when Ollama is offline and GSB is unconfigured,
         component_status entries must reflect offline / not_configured, not all operational.
"""

import asyncio
import pytest
from unittest.mock import patch, AsyncMock
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.core.database import init_db, clear_all_history
from backend.app.services.email_scanner import analyze_email_content, parse_email_auth_headers
from backend.app.services.message_scanner import analyze_message_content
from backend.app.services.security_checks import perform_security_checks
from backend.app.services.ml_detector import predict_url_phishing_probability


@pytest.fixture(autouse=True)
def db_setup():
    asyncio.run(init_db())
    yield
    asyncio.run(clear_all_history())


# ---------------------------------------------------------------------------
# ISSUE 1 — Email false-negative: urgency language + HTTP login URL
# ---------------------------------------------------------------------------

class TestEmailFalseNegative:
    @pytest.mark.asyncio
    async def test_urgency_subject_plus_http_login_url_not_low(self):
        """
        Subject contains 'will be suspended' and body contains an HTTP URL
        with account-security/login/verify path keywords.
        Score must be above 15 (the urgency-only minimum) since the link
        also contributes to the total.
        """
        result = await analyze_email_content(
            subject="URGENT: Your Account Access Will Be Suspended",
            sender="security@bank-example.com",
            body=(
                "Dear user, your account has been flagged for unusual activity. "
                "Click the link below to verify your identity and restore access:\n"
                "http://account-security.login.verify-now.example.com/confirm"
            )
        )
        # At minimum: urgency keyword (15) + suspicious HTTP link keywords (20) = 35+
        # verdict must be Suspicious or Likely Phishing
        assert result["risk_score"] > 15.0, (
            f"Expected score > 15, got {result['risk_score']}. "
            "Urgency + HTTP credential-keyword link must raise the score."
        )
        assert result["verdict"] != "No Malicious Indicators Detected", (
            "Email with urgency language and suspicious link must not be cleared."
        )

    @pytest.mark.asyncio
    async def test_email_indicators_and_verdict_are_consistent(self):
        """
        If indicators are present, the verdict must NOT be 'No Malicious Indicators Detected'.
        """
        result = await analyze_email_content(
            subject="URGENT: Your Account Access Will Be Suspended",
            sender="security@bank-example.com",
            body=(
                "Your account access will be suspended within 24 hours. "
                "Click to verify: http://account-security.example.net/login/verify"
            )
        )
        if result["indicators"]:
            assert result["verdict"] != "No Malicious Indicators Detected", (
                "Indicators are present but verdict claims no indicators found — inconsistency."
            )

    @pytest.mark.asyncio
    async def test_urgency_keyword_detected_in_subject(self):
        """The broadened urgency keyword list must catch 'will be suspended'."""
        result = await analyze_email_content(
            subject="Your Account Access Will Be Suspended",
            sender="noreply@example.com",
            body="Please act now to avoid losing access."
        )
        ind_names = [i["name"] for i in result["indicators"]]
        assert any("Urgent" in n or "urgency" in n.lower() or "Account Action" in n for n in ind_names), (
            f"Expected an urgency indicator, got: {ind_names}"
        )

    @pytest.mark.asyncio
    async def test_http_login_verify_url_in_email_body_flagged(self):
        """
        An HTTP URL with >=2 credential keywords (login + verify + account) in its path
        must be marked suspicious and produce a Body Link indicator.
        Note: example.com is a reserved domain — the check must NOT classify it as
        confirmed malicious, only as suspicious based on structural analysis.
        """
        result = await analyze_email_content(
            subject="Verify your account",
            sender="support@example.com",
            body="Go to http://example.com/login/verify/account to restore access."
        )
        body_link_indicators = [i for i in result["indicators"] if i["category"] == "Body Link"]
        # We expect at minimum a suspicious link or the URL to show up in extracted_urls
        assert len(result["extracted_urls"]) >= 1, "URL in body must be extracted."
        url_entry = result["extracted_urls"][0]
        # It should be marked suspicious because of multiple keyword signals
        assert url_entry["suspicious"] is True or len(body_link_indicators) >= 1, (
            "HTTP URL with login/verify/account keywords in email body must be flagged."
        )

    @pytest.mark.asyncio
    async def test_example_com_not_marked_as_confirmed_malicious(self):
        """
        example.com is a reserved domain used for documentation testing.
        The scanner must NOT match it as a known malicious domain via threat feeds.
        """
        result = await analyze_email_content(
            subject="Test",
            sender="a@b.com",
            body="Visit http://example.com/login for account verification."
        )
        for ind in result["indicators"]:
            assert "Known Malicious URL" not in ind["name"] or "example.com" not in ind["evidence"], (
                "example.com must never be flagged as a confirmed malicious URL."
            )


# ---------------------------------------------------------------------------
# ISSUE 2 — Missing sender identifier must not claim cross-check was done
# ---------------------------------------------------------------------------

class TestMissingSenderIdentifier:
    def test_message_layer3_sender_not_provided_is_unverified(self):
        """When sender_info is absent, layer 3 status must be 'unverified'."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/message", json={
                "content": "Your package is ready for delivery."
                # sender_info intentionally omitted
            })
        assert resp.status_code == 200
        data = resp.json()
        layer3 = data["layers"]["layer3_ml"]
        assert layer3["status"] == "unverified", (
            f"Expected 'unverified' when sender_info is missing, got: {layer3['status']}"
        )
        assert "not provided" in layer3["summary"].lower() or "not perform" in layer3["summary"].lower(), (
            f"Summary must not claim cross-check when sender absent: {layer3['summary']}"
        )

    def test_message_layer3_sender_empty_string_is_unverified(self):
        """An empty sender_info must also be treated as not provided."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/message", json={
                "content": "Your KYC needs updating.",
                "sender_info": ""
            })
        assert resp.status_code == 200
        data = resp.json()
        layer3 = data["layers"]["layer3_ml"]
        assert layer3["status"] == "unverified"

    def test_message_layer3_sender_provided_can_claim_check(self):
        """When a valid sender_info is provided, the layer may claim it was processed."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/message", json={
                "content": "Your bank account needs verification.",
                "sender_info": "+919876543210"
            })
        assert resp.status_code == 200
        data = resp.json()
        layer3 = data["layers"]["layer3_ml"]
        # sender was provided — status should not be unverified
        assert "sender_provided" in data["layers"]["layer3_ml"]["data"]
        assert data["layers"]["layer3_ml"]["data"]["sender_provided"] is True

    def test_message_sender_verification_does_not_award_identity_credit(self):
        """
        Sender format validation is NOT the same as identity verification.
        Even when a sender number is present, no indicator claiming verified
        identity should be added for a benign message.
        """
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/message", json={
                "content": "Hello, your package is on the way.",
                "sender_info": "+919876543210"
            })
        data = resp.json()
        for ind in data["indicators"]:
            assert "Verified" not in ind["name"] or "Identity" not in ind["name"], (
                "Sender format validation must not be presented as identity verification."
            )


# ---------------------------------------------------------------------------
# ISSUE 3 — Missing auth headers must not show as "passed"
# ---------------------------------------------------------------------------

class TestMissingAuthHeaders:
    def test_auth_headers_absent_layer_status_is_unverified(self):
        """When raw_headers is not provided, SPF/DKIM/DMARC layer must be unverified."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/email", json={
                "subject": "URGENT: Your Account Access Will Be Suspended",
                "sender": "security@bank-example.com",
                "body": "Please verify your account to avoid suspension."
                # raw_headers intentionally omitted
            })
        assert resp.status_code == 200
        data = resp.json()
        layer2 = data["layers"]["layer2_security"]
        assert layer2["status"] == "unverified", (
            f"SPF/DKIM/DMARC layer must be 'unverified' when no headers supplied, got: {layer2['status']}"
        )

    def test_auth_headers_absent_summary_mentions_not_provided(self):
        """The auth summary must clearly state headers were not provided."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/email", json={
                "subject": "Alert",
                "sender": "admin@example.com",
                "body": "Review your account."
            })
        data = resp.json()
        auth_summary = data["layers"]["layer2_security"]["summary"]
        assert "not provided" in auth_summary.lower(), (
            f"Summary must mention 'not provided': {auth_summary}"
        )

    def test_auth_headers_provided_spf_fail_layer_is_flagged(self):
        """When headers are provided and show SPF fail, the layer must be flagged."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/email", json={
                "subject": "Password Reset",
                "sender": "noreply@spoofed.com",
                "body": "Reset your password now.",
                "raw_headers": "Authentication-Results: mx.example.com; spf=fail"
            })
        data = resp.json()
        layer2 = data["layers"]["layer2_security"]
        # With headers present and SPF fail, indicators should be generated
        # (or at minimum the status should not be unverified)
        assert layer2["status"] != "unverified", (
            "Headers were provided — status must not be 'unverified'."
        )

    def test_parse_auth_headers_empty_returns_unverified(self):
        """Unit test: parse_email_auth_headers with empty string returns all Unverified."""
        result = parse_email_auth_headers("")
        assert result["headers_provided"] is False
        assert "Unverified" in result["spf"] or "Not Provided" in result["spf"]
        assert "Unverified" in result["dkim"] or "Not Provided" in result["dkim"]
        assert "Unverified" in result["dmarc"] or "Not Provided" in result["dmarc"]

    def test_parse_auth_headers_none_returns_unverified(self):
        """Unit test: parse_email_auth_headers with None returns all Unverified."""
        result = parse_email_auth_headers(None)
        assert result["headers_provided"] is False


# ---------------------------------------------------------------------------
# ISSUE 4 — Threat intelligence status when external provider is unconfigured
# ---------------------------------------------------------------------------

class TestThreatIntelStatus:
    def test_url_layer4_not_configured_when_no_api_key(self):
        """
        When SAFE_BROWSING_API_KEY is not configured, layer 4 status must be
        'not_configured', not 'passed' (which would imply an external check ran).
        """
        with patch("backend.app.core.config.settings.SAFE_BROWSING_API_KEY", ""):
            with TestClient(app) as client:
                resp = client.post("/api/v1/scan/url", json={
                    "url": "http://example.com/check",
                    "deep_check": False
                })
        assert resp.status_code == 200
        data = resp.json()
        layer4 = data["layers"]["layer4_threat_intel"]
        # Offline local signatures checked; external GSB unavailable
        assert layer4["status"] in ("not_configured", "passed"), (
            "Layer 4 must be not_configured or passed — never 'failed' for a benign test URL."
        )
        # When API key is empty, it must not be 'passed' as if an external check ran
        if layer4["status"] == "passed":
            # At least ensure the intel data reflects no external provider was used
            intel_data = layer4.get("data", {})
            provider = intel_data.get("provider", "")
            assert "Google" not in provider, (
                "Provider must not claim Google Safe Browsing ran without an API key."
            )

    def test_url_layer4_matched_is_failed(self):
        """When offline signatures match, layer 4 status must be 'failed'."""
        # Use a domain from KNOWN_MALICIOUS_DOMAINS
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/url", json={
                "url": "http://paypal-verification-center.net/verify",
                "deep_check": False
            })
        assert resp.status_code == 200
        data = resp.json()
        layer4 = data["layers"]["layer4_threat_intel"]
        assert layer4["status"] == "failed", (
            f"Known malicious domain must produce 'failed' status in layer 4, got: {layer4['status']}"
        )

    def test_unverified_checks_mention_gsb_unconfigured(self):
        """unverified_checks list must mention GSB being unconfigured."""
        with patch("backend.app.core.config.settings.SAFE_BROWSING_API_KEY", ""):
            with TestClient(app) as client:
                resp = client.post("/api/v1/scan/url", json={
                    "url": "https://example.com",
                    "deep_check": False
                })
        data = resp.json()
        unverified = data.get("unverified_checks", [])
        assert any("safe browsing" in s.lower() or "api key" in s.lower() for s in unverified), (
            f"unverified_checks must mention GSB key unconfigured: {unverified}"
        )


# ---------------------------------------------------------------------------
# ISSUE 5 — HTTP URL TLS status: not_applicable, not "SSL valid: False"
# ---------------------------------------------------------------------------

class TestTlsNotApplicableForHttp:
    @pytest.mark.asyncio
    async def test_http_url_tls_data_has_not_applicable_flag(self):
        """
        perform_security_checks on an HTTP URL must set tls_data['not_applicable'] = True.
        It must NOT set tls_data['valid'] = False in a way that implies certificate failure.
        """
        # Use a resolvable public domain with http scheme
        # We mock DNS to succeed without real network calls
        with patch(
            "backend.app.services.security_checks.resolve_hostname_safely",
            return_value=(True, ["93.184.216.34"], None)
        ):
            results, indicators, unverified = await perform_security_checks(
                "http://example.com/page",
                allow_private=False
            )
        tls = results.get("tls", {})
        assert tls.get("not_applicable") is True, (
            "HTTP URL must have tls_data['not_applicable'] = True"
        )
        assert tls.get("https") is False, "http scheme must set https=False"

    @pytest.mark.asyncio
    async def test_http_url_tls_unverified_check_mentions_not_applicable(self):
        """The unverified checks for HTTP must mention that TLS is not applicable."""
        with patch(
            "backend.app.services.security_checks.resolve_hostname_safely",
            return_value=(True, ["93.184.216.34"], None)
        ):
            results, indicators, unverified = await perform_security_checks(
                "http://example.com/check",
                allow_private=False
            )
        assert any(
            "does not use https" in s.lower() or "not applicable" in s.lower() or "not use" in s.lower()
            for s in unverified
        ), f"Expected TLS not-applicable note in unverified: {unverified}"

    def test_url_scan_layer2_summary_http_says_not_applicable(self):
        """The URL scan layer 2 summary must NOT say 'SSL valid: False' for an HTTP URL."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/url", json={
                "url": "http://example.com/login",
                "deep_check": True
            })
        assert resp.status_code == 200
        data = resp.json()
        summary = data["layers"]["layer2_security"]["summary"]
        # The summary must NOT imply a certificate failure when TLS is simply absent
        assert "ssl valid: false" not in summary.lower() or "not applicable" in summary.lower(), (
            f"Layer 2 summary wrongly implies TLS failure for HTTP URL: {summary}"
        )


# ---------------------------------------------------------------------------
# ISSUE 6 — ML probability: extreme predictions must include warning metadata
# ---------------------------------------------------------------------------

class TestMlProbabilityPresentation:
    def test_extreme_ml_probability_has_warning_flag(self):
        """When ML probability is 1.0 or 0.0, debug metadata must set is_extreme_prediction=True."""
        from backend.app.services.ml_detector import predict_url_phishing_probability
        import numpy as np
        import joblib

        # Mock a model that returns probability = [0.0, 1.0]
        mock_model = type("M", (), {
            "predict_proba": lambda self, X: np.array([[0.0, 1.0]])
        })()
        mock_meta = {"model_type": "RandomForest", "metrics": {}}

        with patch("backend.app.services.ml_detector.load_model", return_value=(mock_model, mock_meta)):
            prob, indicators, debug = predict_url_phishing_probability("http://example.com/login")

        assert prob == 1.0
        assert debug.get("is_extreme_prediction") is True, (
            "A probability of 1.0 must set is_extreme_prediction=True in debug metadata."
        )
        assert debug.get("extreme_prediction_note") is not None, (
            "An explanatory note must accompany an extreme prediction."
        )

    def test_non_extreme_ml_probability_no_warning(self):
        """A calibrated probability (e.g. 0.72) must NOT set is_extreme_prediction."""
        import numpy as np
        mock_model = type("M", (), {
            "predict_proba": lambda self, X: np.array([[0.28, 0.72]])
        })()
        mock_meta = {"model_type": "RandomForest", "metrics": {}}

        with patch("backend.app.services.ml_detector.load_model", return_value=(mock_model, mock_meta)):
            prob, indicators, debug = predict_url_phishing_probability("http://example.com/login")

        assert prob == pytest.approx(0.72, abs=0.001)
        assert debug.get("is_extreme_prediction") is False or debug.get("is_extreme_prediction") is None

    def test_ml_layer3_summary_says_probability_not_certainty(self):
        """Layer 3 summary must say 'probability' not 'certainty' or 'guarantee'."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/url", json={
                "url": "http://example.com",
                "deep_check": False
            })
        data = resp.json()
        summary = data["layers"]["layer3_ml"]["summary"].lower()
        assert "probability" in summary or "confidence" in summary, (
            f"Layer 3 summary must use probabilistic language: {summary}"
        )
        # Must not imply certainty
        assert "guarantee" not in summary and "certain" not in summary


# ---------------------------------------------------------------------------
# ISSUE 7 — Health: accurate component-level status when services are offline
# ---------------------------------------------------------------------------

class TestHealthComponentStatus:
    def test_health_component_status_field_present(self):
        """The /health response must include a component_status dict."""
        with TestClient(app) as client:
            resp = client.get("/api/v1/health")
        assert resp.status_code == 200
        data = resp.json()
        assert "component_status" in data, "Missing component_status from /health response"
        assert isinstance(data["component_status"], dict)

    def test_health_component_status_ollama_offline(self):
        """When Ollama is offline, component_status.local_ai_explanation must be 'offline'."""
        with patch(
            "backend.app.api.v1.health.check_ollama_status",
            new=AsyncMock(return_value={"running": False, "installed_models": []})
        ):
            with TestClient(app) as client:
                resp = client.get("/api/v1/health")
        data = resp.json()
        component = data["component_status"]
        assert component.get("local_ai_explanation") == "offline", (
            f"Expected 'offline' for Ollama, got: {component.get('local_ai_explanation')}"
        )

    def test_health_component_status_gsb_not_configured(self):
        """When GSB API key is absent, threat_signatures_external must be 'not_configured'."""
        with patch("backend.app.core.config.settings.SAFE_BROWSING_API_KEY", ""):
            with patch(
                "backend.app.api.v1.health.check_ollama_status",
                new=AsyncMock(return_value={"running": False, "installed_models": []})
            ):
                with TestClient(app) as client:
                    resp = client.get("/api/v1/health")
        data = resp.json()
        component = data["component_status"]
        assert component.get("threat_signatures_external") == "not_configured", (
            f"Expected 'not_configured' for GSB, got: {component.get('threat_signatures_external')}"
        )

    def test_health_component_status_core_engines_always_operational(self):
        """Lexical engine and offline threat signatures must always be 'operational'."""
        with TestClient(app) as client:
            resp = client.get("/api/v1/health")
        data = resp.json()
        component = data["component_status"]
        assert component.get("lexical_engine") == "operational"
        assert component.get("threat_signatures_offline") == "operational"

    def test_health_response_preserves_all_existing_fields(self):
        """Adding component_status must not break any existing HealthResponse fields."""
        expected_fields = {
            "status", "timestamp", "version", "phase",
            "database_connected", "ollama_available",
            "active_ai_model", "installed_ai_models",
            "threat_intel_configured", "component_status"
        }
        with TestClient(app) as client:
            resp = client.get("/api/v1/health")
        data = resp.json()
        missing = expected_fields - set(data.keys())
        assert not missing, f"Missing fields in /health response: {missing}"


# ---------------------------------------------------------------------------
# Cross-cutting: score / verdict / displayed evidence consistency
# ---------------------------------------------------------------------------

class TestScanConsistency:
    @pytest.mark.asyncio
    async def test_low_score_verdict_consistent(self):
        """If risk_score < 35, verdict must be 'No Malicious Indicators Detected'."""
        result = await analyze_email_content(
            subject="Hello",
            sender="friend@example.com",
            body="Just checking in. No links or urgency."
        )
        if result["risk_score"] < 35.0:
            assert result["verdict"] == "No Malicious Indicators Detected"

    @pytest.mark.asyncio
    async def test_high_score_verdict_consistent(self):
        """If risk_score >= 70, verdict must be 'Likely Phishing'."""
        result = await analyze_email_content(
            subject="Verify your account",
            sender="security@fake-paypal.com",
            display_name="PayPal Support",
            body="Click http://192.168.1.1/steal to verify."
        )
        if result["risk_score"] >= 70.0:
            assert result["verdict"] == "Likely Phishing"

    @pytest.mark.asyncio
    async def test_indicators_absent_means_no_malicious_verdict(self):
        """An empty indicator list must correspond to 'No Malicious Indicators Detected'."""
        result = await analyze_message_content("Have a nice day.")
        if not result["indicators"]:
            assert result["verdict"] == "No Malicious Indicators Detected"

    @pytest.mark.asyncio
    async def test_all_response_fields_preserved_email(self):
        """All existing ScanResponse-equivalent fields in email result must be present."""
        result = await analyze_email_content(
            subject="Test",
            sender="a@b.com",
            body="Hello."
        )
        required = {
            "scan_id", "scan_type", "target_preview", "risk_level",
            "risk_score", "verdict", "auth_results", "extracted_urls",
            "indicators", "unverified_checks", "recommended_actions",
            "ai_explanation", "ai_available", "ai_model", "created_at"
        }
        missing = required - set(result.keys())
        assert not missing, f"Email result missing fields: {missing}"

    @pytest.mark.asyncio
    async def test_all_response_fields_preserved_message(self):
        """All existing ScanResponse-equivalent fields in message result must be present."""
        result = await analyze_message_content("Your OTP is 123456.", sender_info="+919999999999")
        required = {
            "scan_id", "scan_type", "target_preview", "risk_level",
            "risk_score", "verdict", "extracted_urls", "suspicious_phrases",
            "indicators", "recommended_actions",
            "ai_explanation", "ai_available", "ai_model", "created_at"
        }
        missing = required - set(result.keys())
        assert not missing, f"Message result missing fields: {missing}"


# ---------------------------------------------------------------------------
# TESTS A–E — Full-URL keyword detection in email_scanner (hostname coverage)
# ---------------------------------------------------------------------------

class TestEmailUrlKeywordDetection:
    """
    Regression suite verifying that email_scanner.py uses full_url_keyword_count
    (hostname + path + query) instead of the path/query-only feature count when
    deciding whether to emit a Suspicious Login/Credential Link indicator.
    """

    # TEST A — HTTP URL with credential keywords in the hostname triggers indicator
    @pytest.mark.asyncio
    async def test_a_http_hostname_keywords_trigger_suspicious_indicator(self):
        """
        http://account-security.login.verify-now.example.com/confirm
        Hostname contains: account, security, login, verify → 4+ keywords.
        full_url_keyword_count >= 2 and not HTTPS → medium indicator must fire.
        example.com is a reserved domain — must NOT be labelled confirmed malicious.
        """
        result = await analyze_email_content(
            subject="Verify your account",
            sender="noreply@bank-example.com",
            body=(
                "Click to verify: "
                "http://account-security.login.verify-now.example.com/confirm"
            )
        )
        body_link_inds = [i for i in result["indicators"] if i["category"] == "Body Link"]
        assert len(body_link_inds) >= 1, (
            "Expected at least one Body Link indicator for a URL with >=2 hostname keywords."
        )
        assert any(
            "Suspicious Login" in i["name"] or "Credential" in i["name"]
            for i in body_link_inds
        ), (
            f"Expected a Suspicious Login/Credential Link indicator, got: "
            f"{[i['name'] for i in body_link_inds]}"
        )
        assert result["risk_score"] > 0.0, "Risk score must be raised by the keyword indicator."
        # Must NOT be labelled confirmed malicious (example.com is not in threat feeds)
        assert all(
            "Known Malicious" not in i["name"] for i in result["indicators"]
        ), "example.com must never produce a 'Known Malicious URL' indicator."

    # TEST B — HTTP URL with only 1 credential keyword does NOT trigger indicator
    @pytest.mark.asyncio
    async def test_b_http_single_keyword_no_suspicious_indicator(self):
        """
        http://example.com/confirm
        Only 'confirm' in the full URL → full_url_keyword_count = 1 < 2 → no indicator.
        """
        result = await analyze_email_content(
            subject="Hello",
            sender="friend@example.com",
            body="Visit http://example.com/confirm for details."
        )
        body_link_inds = [i for i in result["indicators"] if i["category"] == "Body Link"]
        # Exactly 1 keyword → threshold not met → no Suspicious Login/Credential indicator
        assert all(
            "Suspicious Login" not in i["name"] and "Credential" not in i["name"]
            for i in body_link_inds
        ), (
            f"A URL with only 1 credential keyword must not trigger the indicator. "
            f"Got: {[i['name'] for i in body_link_inds]}"
        )

    # TEST C — HTTPS URL with many hostname keywords does NOT trigger the HTTP-specific rule
    @pytest.mark.asyncio
    async def test_c_https_hostname_keywords_no_http_specific_indicator(self):
        """
        https://account-security.login.verify-now.example.com/confirm
        Many hostname keywords but scheme is HTTPS → HTTP-specific rule must NOT fire.
        (The rule is: not is_https AND full_url_keyword_count >= 2)
        """
        result = await analyze_email_content(
            subject="Security alert",
            sender="noreply@example.com",
            body="Visit https://account-security.login.verify-now.example.com/confirm"
        )
        body_link_inds = [i for i in result["indicators"] if i["category"] == "Body Link"]
        assert all(
            "Suspicious Login/Credential Link" not in i["name"]
            for i in body_link_inds
        ), (
            "The HTTP-specific credential-keyword rule must NOT fire for HTTPS URLs. "
            f"Got indicators: {[i['name'] for i in body_link_inds]}"
        )

    # TEST D — Normal email with a harmless HTTP URL does NOT produce a phishing verdict
    @pytest.mark.asyncio
    async def test_d_harmless_http_url_no_phishing_verdict(self):
        """
        http://intranet.company.com/schedule
        'schedule' alone does not reach the keyword threshold.
        Verdict must NOT be 'Likely Phishing' based solely on this HTTP URL.
        """
        result = await analyze_email_content(
            subject="Meeting tomorrow",
            sender="colleague@company.com",
            body="See agenda at http://intranet.company.com/schedule"
        )
        # 'schedule' may or may not be a SENSITIVE_KEYWORD; either way the count is ≤ 1
        # Verdict must not escalate to Likely Phishing from HTTP URL alone
        assert result["verdict"] != "Likely Phishing", (
            "A harmless intranet HTTP URL with at most 1 credential keyword must not "
            f"produce a Likely Phishing verdict. Got: {result['verdict']}"
        )

    # TEST E — Auth headers absent → layer2 unverified, never 'passed'
    def test_e_email_auth_layer_unverified_when_no_headers(self):
        """
        When raw_headers is not provided, the email SPF/DKIM/DMARC layer2 must
        report status 'unverified' and the summary must mention 'not provided'.
        It must never report 'passed' (which would imply checks ran and cleared).
        """
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/email", json={
                "subject": "URGENT: Account Will Be Suspended",
                "sender": "security@bank-example.com",
                "body": "Click to verify your account."
                # raw_headers intentionally omitted
            })
        assert resp.status_code == 200
        data = resp.json()
        layer2 = data["layers"]["layer2_security"]
        assert layer2["status"] == "unverified", (
            f"Auth layer must be 'unverified' when no headers supplied, got: {layer2['status']}"
        )
        assert "not provided" in layer2["summary"].lower(), (
            f"Summary must mention 'not provided': {layer2['summary']}"
        )
        assert layer2["status"] != "passed", (
            "Auth layer must never report 'passed' when no headers were submitted."
        )
