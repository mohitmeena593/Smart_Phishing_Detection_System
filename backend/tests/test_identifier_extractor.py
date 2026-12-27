"""
Tests for the identifier extraction service.

Coverage:
- Valid Indian mobile phone numbers
- Invalid / ambiguous phone numbers that must NOT be extracted
- Email address extraction
- UPI/VPA candidate extraction (known PSP handles vs generic)
- Ordinary email addresses that must NOT become confirmed VPAs
- PAN format extraction and masking
- Aadhaar candidate extraction and masking
- URL extraction
- Domain extraction
- Duplicate deduplication
- Mixed-language / mixed-script messages
- Empty and malformed input
- Large input safety
- Sensitive-data masking invariant
- API-level integration: extracted_identifiers field present in all 3 scan endpoints
"""

import asyncio
import pytest
from fastapi.testclient import TestClient

from backend.app.services.identifier_extractor import (
    extract_identifiers,
    _mask_aadhaar,
    _mask_pan,
    _mask_phone,
    _mask_email,
)
from backend.app.main import app
from backend.app.core.database import init_db, clear_all_history


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _types(results):
    return [r["type"] for r in results]


def _masked_values(results):
    return [r["masked_value"] for r in results]


def _by_type(results, t):
    return [r for r in results if r["type"] == t]


@pytest.fixture(autouse=True)
def db_setup():
    asyncio.run(init_db())
    yield
    asyncio.run(clear_all_history())


# ===========================================================================
# PART 1 — Phone number extraction
# ===========================================================================

class TestPhoneExtraction:
    def test_valid_10digit_starting_6(self):
        res = extract_identifiers("Call me at 6234567890 for details.")
        phones = _by_type(res, "indian_mobile")
        assert len(phones) == 1
        assert phones[0]["confidence"] == "high"
        assert phones[0]["validation_status"] == "format_valid"

    def test_valid_10digit_starting_9(self):
        res = extract_identifiers("Contact: 9876543210")
        phones = _by_type(res, "indian_mobile")
        assert len(phones) == 1

    def test_valid_with_plus91_prefix(self):
        res = extract_identifiers("WhatsApp: +91 9123456789")
        phones = _by_type(res, "indian_mobile")
        assert len(phones) == 1

    def test_valid_with_0091_prefix(self):
        res = extract_identifiers("Dial 0091 8012345678")
        phones = _by_type(res, "indian_mobile")
        assert len(phones) == 1

    def test_invalid_starts_with_5(self):
        """Numbers starting with 5 are not valid Indian mobile numbers."""
        res = extract_identifiers("Number: 5234567890")
        phones = _by_type(res, "indian_mobile")
        assert len(phones) == 0

    def test_invalid_starts_with_1(self):
        res = extract_identifiers("Account: 1234567890")
        phones = _by_type(res, "indian_mobile")
        assert len(phones) == 0

    def test_11digit_not_extracted_as_phone(self):
        """11-digit numbers should not be extracted as a 10-digit phone."""
        res = extract_identifiers("Account number: 98765432101")
        phones = _by_type(res, "indian_mobile")
        assert len(phones) == 0, "11-digit number must not be treated as phone"

    def test_phone_embedded_in_larger_number_not_extracted(self):
        """A 10-digit sequence inside a 14-digit number must not be extracted."""
        res = extract_identifiers("IFSC: 123498765432109876")
        phones = _by_type(res, "indian_mobile")
        assert len(phones) == 0

    def test_duplicate_phone_deduped(self):
        res = extract_identifiers("Call 9876543210 or 9876543210 again.")
        phones = _by_type(res, "indian_mobile")
        assert len(phones) == 1, "Duplicate phone should appear once"

    def test_phone_masked_correctly(self):
        res = extract_identifiers("Phone: 9812345678")
        phones = _by_type(res, "indian_mobile")
        assert len(phones) == 1
        mv = phones[0]["masked_value"]
        # Format: first2 + XXXXX + last3
        assert "XXXXX" in mv
        assert len(mv) == 10
        # First 2 and last 3 digits must NOT be masked
        assert not mv.startswith("XX")
        assert not mv.endswith("XXX")

    def test_phone_plaintext_not_in_masked_value(self):
        """The full 10-digit number must not appear in the masked value."""
        raw_phone = "9876543210"
        res = extract_identifiers(f"Phone: {raw_phone}")
        phones = _by_type(res, "indian_mobile")
        assert len(phones) == 1
        assert raw_phone not in phones[0]["masked_value"]


# ===========================================================================
# PART 2 — Email extraction
# ===========================================================================

class TestEmailExtraction:
    def test_standard_email(self):
        res = extract_identifiers("Contact us at support@example.com for help.")
        emails = _by_type(res, "email_address")
        assert len(emails) == 1
        assert emails[0]["validation_status"] == "format_valid"

    def test_email_with_plus_tag(self):
        res = extract_identifiers("user+tag@gmail.com")
        emails = _by_type(res, "email_address")
        assert len(emails) >= 1

    def test_email_masking(self):
        res = extract_identifiers("victim@phishing.com")
        emails = _by_type(res, "email_address")
        assert len(emails) == 1
        mv = emails[0]["masked_value"]
        assert "***@" in mv
        # First 2 chars of local part preserved
        assert mv.startswith("vi")

    def test_email_short_local_masking(self):
        """Local part ≤2 chars: use '**@domain'."""
        masked = _mask_email("ab@example.com")
        assert masked == "ab***@example.com"

    def test_duplicate_email_deduped(self):
        res = extract_identifiers("bad@evil.com bad@evil.com bad@evil.com")
        emails = _by_type(res, "email_address")
        assert len(emails) == 1

    def test_multiple_different_emails(self):
        res = extract_identifiers("From: alice@a.com To: bob@b.org CC: carol@c.net")
        emails = _by_type(res, "email_address")
        assert len(emails) == 3


# ===========================================================================
# PART 3 — UPI / VPA extraction
# ===========================================================================

class TestUpiExtraction:
    def test_known_psp_handle_paytm(self):
        res = extract_identifiers("Pay to: victim@paytm")
        upis = _by_type(res, "upi_vpa")
        assert len(upis) == 1
        assert upis[0]["confidence"] == "high"
        assert upis[0]["validation_status"] == "known_psp_handle"

    def test_known_psp_handle_oksbi(self):
        res = extract_identifiers("Send money to attacker@oksbi")
        upis = _by_type(res, "upi_vpa")
        assert len(upis) == 1

    def test_known_psp_handle_ybl(self):
        res = extract_identifiers("UPI: fraudster@ybl transfer now")
        upis = _by_type(res, "upi_vpa")
        assert len(upis) == 1
        assert upis[0]["confidence"] == "high"

    def test_standard_email_not_extracted_as_upi(self):
        """user@gmail.com is a standard email, NOT a UPI VPA."""
        res = extract_identifiers("sender@gmail.com")
        upis = _by_type(res, "upi_vpa")
        assert len(upis) == 0, "Standard internet domain must not be classified as UPI"

    def test_standard_email_not_extracted_as_upi_dotcom(self):
        res = extract_identifiers("contact@paypal.com")
        upis = _by_type(res, "upi_vpa")
        assert len(upis) == 0

    def test_upi_masked(self):
        res = extract_identifiers("victim@paytm")
        upis = _by_type(res, "upi_vpa")
        assert len(upis) == 1
        mv = upis[0]["masked_value"]
        assert "***@" in mv

    def test_duplicate_upi_deduped(self):
        res = extract_identifiers("victim@paytm victim@paytm")
        upis = _by_type(res, "upi_vpa")
        assert len(upis) == 1


# ===========================================================================
# PART 4 — PAN extraction
# ===========================================================================

class TestPanExtraction:
    def test_valid_pan_individual(self):
        """PAN format: 5 uppercase letters + 4 digits + 1 uppercase (4th char P = Individual)."""
        res = extract_identifiers("Please verify PAN: ABCPE1234F")
        pans = _by_type(res, "pan")
        assert len(pans) == 1
        assert "Individual" in pans[0]["validation_status"]
        assert pans[0]["confidence"] == "high"

    def test_valid_pan_company(self):
        res = extract_identifiers("Company PAN is XYZCA5678B")
        pans = _by_type(res, "pan")
        assert len(pans) == 1
        assert "Company" in pans[0]["validation_status"]

    def test_pan_masking(self):
        """Masked PAN shows first 3 chars + XXXXXXX."""
        masked = _mask_pan("ABCPE1234F")
        assert masked == "ABCXXXXXXX"
        assert "1234" not in masked

    def test_pan_masked_in_extraction(self):
        res = extract_identifiers("Your PAN ABCPE1234F is required.")
        pans = _by_type(res, "pan")
        assert len(pans) == 1
        assert "1234" not in pans[0]["masked_value"]
        assert "ABCPE1234F" not in pans[0]["masked_value"]

    def test_lowercase_pan_not_extracted(self):
        """PAN must be uppercase; lowercase should not match."""
        res = extract_identifiers("pan: abcpe1234f")
        pans = _by_type(res, "pan")
        assert len(pans) == 0

    def test_invalid_length_not_pan(self):
        """9-char or 11-char strings must not match PAN."""
        res = extract_identifiers("ABCDE1234 or ABCDE12345F")
        pans = _by_type(res, "pan")
        assert len(pans) == 0

    def test_duplicate_pan_deduped(self):
        res = extract_identifiers("ABCPE1234F and ABCPE1234F again")
        pans = _by_type(res, "pan")
        assert len(pans) == 1


# ===========================================================================
# PART 5 — Aadhaar extraction and masking
# ===========================================================================

class TestAadhaarExtraction:
    def test_12digit_spaced_aadhaar(self):
        res = extract_identifiers("Aadhaar: 2345 6789 0123")
        aadhaars = _by_type(res, "aadhaar")
        assert len(aadhaars) == 1
        assert aadhaars[0]["validation_status"] == "format_candidate"

    def test_12digit_hyphenated_aadhaar(self):
        res = extract_identifiers("ID: 2345-6789-0123")
        aadhaars = _by_type(res, "aadhaar")
        assert len(aadhaars) == 1

    def test_aadhaar_masking(self):
        """Aadhaar must show XXXX XXXX <last4>."""
        masked = _mask_aadhaar("2345 6789 0123")
        assert masked == "XXXX XXXX 0123"
        assert "2345" not in masked
        assert "6789" not in masked

    def test_aadhaar_masked_in_extraction(self):
        res = extract_identifiers("Aadhaar: 2345 6789 0123")
        aadhaars = _by_type(res, "aadhaar")
        assert len(aadhaars) == 1
        mv = aadhaars[0]["masked_value"]
        assert "2345" not in mv
        assert "6789" not in mv
        assert "0123" in mv

    def test_aadhaar_starting_with_0_rejected(self):
        """Aadhaar does not start with 0."""
        res = extract_identifiers("Number: 0234 5678 9012")
        aadhaars = _by_type(res, "aadhaar")
        assert len(aadhaars) == 0

    def test_aadhaar_starting_with_1_rejected(self):
        """Aadhaar does not start with 1."""
        res = extract_identifiers("Number: 1234 5678 9012")
        aadhaars = _by_type(res, "aadhaar")
        assert len(aadhaars) == 0

    def test_all_same_digits_rejected(self):
        """1111 1111 1111 must be rejected (insufficient digit diversity)."""
        res = extract_identifiers("Test: 1111 1111 1111")
        aadhaars = _by_type(res, "aadhaar")
        assert len(aadhaars) == 0

    def test_embedded_in_longer_sequence_not_extracted(self):
        """12-digit number embedded inside a longer digit run must not be extracted."""
        res = extract_identifiers("Account: 123456789012345")
        aadhaars = _by_type(res, "aadhaar")
        assert len(aadhaars) == 0

    def test_duplicate_aadhaar_deduped(self):
        res = extract_identifiers("2345 6789 0123 and 2345 6789 0123")
        aadhaars = _by_type(res, "aadhaar")
        assert len(aadhaars) == 1


# ===========================================================================
# PART 6 — URL and domain extraction
# ===========================================================================

class TestUrlDomainExtraction:
    def test_http_url_extracted(self):
        res = extract_identifiers("Visit http://evil-site.tk/login now")
        urls = _by_type(res, "url")
        assert len(urls) == 1
        assert urls[0]["masked_value"].startswith("http://")

    def test_https_url_extracted(self):
        res = extract_identifiers("Click https://phishing.com/verify")
        urls = _by_type(res, "url")
        assert len(urls) == 1

    def test_www_url_extracted(self):
        res = extract_identifiers("Go to www.scam-site.com for prize")
        urls = _by_type(res, "url")
        assert len(urls) == 1

    def test_url_not_masked(self):
        """URLs are evidence — they must not be masked."""
        res = extract_identifiers("http://evil.tk/page")
        urls = _by_type(res, "url")
        assert len(urls) == 1
        assert urls[0]["masked_value"] == "http://evil.tk/page"

    def test_duplicate_url_deduped(self):
        res = extract_identifiers("http://evil.tk http://evil.tk")
        urls = _by_type(res, "url")
        assert len(urls) == 1

    def test_domain_standalone_extracted(self):
        res = extract_identifiers("Suspicious domain: badsite.xyz detected")
        domains = _by_type(res, "domain")
        assert len(domains) >= 1

    def test_domain_inside_url_not_duplicated(self):
        """A domain that is already captured as part of a URL must not also appear as domain."""
        res = extract_identifiers("http://evil.tk/path")
        urls = _by_type(res, "url")
        domains = _by_type(res, "domain")
        url_texts = [u["masked_value"] for u in urls]
        for d in domains:
            assert not any(d["masked_value"] in u for u in url_texts), (
                f"Domain '{d['masked_value']}' duplicated — already in URL"
            )


# ===========================================================================
# PART 7 — Edge cases
# ===========================================================================

class TestEdgeCases:
    def test_empty_string_returns_empty(self):
        assert extract_identifiers("") == []

    def test_none_equivalent_returns_empty(self):
        assert extract_identifiers(None) == []  # type: ignore[arg-type]

    def test_whitespace_only(self):
        assert extract_identifiers("   \n\t  ") == []

    def test_large_input_does_not_crash(self):
        """100k+ character input must be handled without error."""
        big = "Call 9876543210. " * 10_000  # ~170k chars
        result = extract_identifiers(big)
        assert isinstance(result, list)

    def test_non_string_input_returns_empty(self):
        assert extract_identifiers(42) == []  # type: ignore[arg-type]
        assert extract_identifiers(["list"]) == []  # type: ignore[arg-type]

    def test_mixed_hindi_english_message(self):
        """Mixed-language message with embedded phone and URL still extracts correctly."""
        msg = "आपका खाता बंद हो गया। Call 9988776655 or visit http://fraud-bank.tk"
        res = extract_identifiers(msg, source_label="message_content")
        phones = _by_type(res, "indian_mobile")
        urls = _by_type(res, "url")
        assert len(phones) == 1
        assert len(urls) == 1

    def test_source_label_in_location(self):
        """source_location must include the provided source_label."""
        res = extract_identifiers("9876543210", source_label="sms_body")
        assert len(res) == 1
        assert res[0]["source_location"].startswith("sms_body:")

    def test_no_identifiers_in_clean_text(self):
        """Plain text with no identifiers must return empty list."""
        res = extract_identifiers("Hello, please review the attached document and let me know.")
        assert len(res) == 0

    def test_all_types_in_one_message(self):
        """A message containing all identifier types must return all of them."""
        msg = (
            "URGENT: Verify KYC. Call +91 9876543210. "
            "Send OTP to attacker@paytm. "
            "Your PAN ABCPE1234F and Aadhaar 2345 6789 0123 required. "
            "Click http://phish.tk/verify. Email us at help@example.com"
        )
        res = extract_identifiers(msg)
        types_found = set(_types(res))
        assert "indian_mobile" in types_found
        assert "upi_vpa" in types_found
        assert "pan" in types_found
        assert "aadhaar" in types_found
        assert "url" in types_found
        assert "email_address" in types_found


# ===========================================================================
# PART 8 — Masking unit tests (privacy invariants)
# ===========================================================================

class TestMaskingHelpers:
    def test_mask_aadhaar_12digit(self):
        assert _mask_aadhaar("234567890123") == "XXXX XXXX 0123"

    def test_mask_aadhaar_spaced(self):
        assert _mask_aadhaar("2345 6789 0123") == "XXXX XXXX 0123"

    def test_mask_aadhaar_hyphenated(self):
        assert _mask_aadhaar("2345-6789-0123") == "XXXX XXXX 0123"

    def test_mask_pan_standard(self):
        assert _mask_pan("ABCPE1234F") == "ABCXXXXXXX"

    def test_mask_pan_preserves_first3(self):
        result = _mask_pan("XYZCA5678B")
        assert result[:3] == "XYZ"
        assert "5678" not in result

    def test_mask_phone_format(self):
        result = _mask_phone("9876543210")
        assert result == "98XXXXX210"
        assert "76543" not in result

    def test_mask_email_long_local(self):
        result = _mask_email("victim@phishing.com")
        assert result == "vi***@phishing.com"

    def test_mask_email_short_local(self):
        result = _mask_email("ab@x.com")
        assert result == "ab***@x.com"


# ===========================================================================
# PART 9 — Privacy: sensitive data must not appear in masked values
# ===========================================================================

class TestPrivacyInvariants:
    SENSITIVE_CASES = [
        ("2345 6789 0123", "aadhaar"),
        ("ABCPE1234F", "pan"),
        ("9876543210", "indian_mobile"),
    ]

    def test_aadhaar_plaintext_not_in_masked_value(self):
        raw = "2345 6789 0123"
        res = extract_identifiers(f"Aadhaar: {raw}")
        aadhaars = _by_type(res, "aadhaar")
        assert len(aadhaars) == 1
        # Remove spaces from raw for substring check
        assert raw.replace(" ", "") not in aadhaars[0]["masked_value"].replace(" ", "")

    def test_pan_plaintext_not_in_masked_value(self):
        raw = "ABCPE1234F"
        res = extract_identifiers(f"PAN: {raw}")
        pans = _by_type(res, "pan")
        assert len(pans) == 1
        assert raw not in pans[0]["masked_value"]

    def test_phone_plaintext_not_in_masked_value(self):
        raw = "9876543210"
        res = extract_identifiers(f"Call: {raw}")
        phones = _by_type(res, "indian_mobile")
        assert len(phones) == 1
        assert raw not in phones[0]["masked_value"]


# ===========================================================================
# PART 10 — API integration: extracted_identifiers field in scan responses
# ===========================================================================

class TestApiExtractedIdentifiers:
    def test_url_scan_has_extracted_identifiers_field(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/url", json={
                "url": "https://www.example.com",
                "deep_check": False
            })
        assert resp.status_code == 200
        data = resp.json()
        assert "extracted_identifiers" in data, "extracted_identifiers field missing from URL scan"
        assert isinstance(data["extracted_identifiers"], list)

    def test_message_scan_has_extracted_identifiers_with_phone(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/message", json={
                "content": "URGENT: Call 9876543210 to verify your bank account!"
            })
        assert resp.status_code == 200
        data = resp.json()
        assert "extracted_identifiers" in data
        ids = data["extracted_identifiers"]
        phones = [i for i in ids if i["type"] == "indian_mobile"]
        assert len(phones) == 1
        # Phone must be masked
        assert "9876543210" not in phones[0]["masked_value"]

    def test_email_scan_has_extracted_identifiers_with_upi(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/email", json={
                "subject": "Account Alert",
                "sender": "noreply@gmail.com",
                "body": "Please pay to attacker@paytm immediately. Deadline in 1 hour."
            })
        assert resp.status_code == 200
        data = resp.json()
        assert "extracted_identifiers" in data
        ids = data["extracted_identifiers"]
        upis = [i for i in ids if i["type"] == "upi_vpa"]
        assert len(upis) >= 1
        assert upis[0]["confidence"] == "high"

    def test_message_scan_no_identifiers_in_clean_text(self):
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/message", json={
                "content": "Hey, how are you doing today?"
            })
        assert resp.status_code == 200
        data = resp.json()
        assert "extracted_identifiers" in data
        assert data["extracted_identifiers"] == []

    def test_identifier_field_is_list_not_null(self):
        """extracted_identifiers must always be a list, never null."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/url", json={
                "url": "https://www.wikipedia.org",
                "deep_check": False
            })
        assert resp.status_code == 200
        ids = resp.json().get("extracted_identifiers")
        assert ids is not None
        assert isinstance(ids, list)

    def test_extracted_identifier_schema_fields(self):
        """Every identifier in the response must have all 5 required fields."""
        with TestClient(app) as client:
            resp = client.post("/api/v1/scan/message", json={
                "content": "Call 9876543210 or visit http://evil.tk/verify"
            })
        assert resp.status_code == 200
        ids = resp.json()["extracted_identifiers"]
        required_fields = {"type", "masked_value", "confidence", "validation_status", "source_location"}
        for item in ids:
            missing = required_fields - set(item.keys())
            assert not missing, f"Identifier missing fields: {missing}. Got: {item}"
