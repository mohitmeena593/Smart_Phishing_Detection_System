import pytest
from backend.app.services.message_scanner import analyze_message_content
from backend.app.services.email_scanner import analyze_email_content, parse_email_auth_headers


@pytest.mark.asyncio
async def test_message_scam_detection():
    # Urgent OTP theft SMS
    scam_msg = "URGENT: Your bank account is suspended! Please share your OTP immediately to verify: http://evil-bank.xyz"
    result = await analyze_message_content(scam_msg, sender_info="+919876543210")
    
    assert result["risk_level"] in ("High", "Critical")
    assert result["verdict"] in ("Likely Phishing", "Known Malicious")
    assert len(result["extracted_urls"]) == 1
    assert any("OTP" in i["name"] or "Suspension" in i["name"] for i in result["indicators"])


@pytest.mark.asyncio
async def test_email_spoofing_detection():
    # Display name says PayPal, but sender is random gmail
    result = await analyze_email_content(
        subject="Important: Your account has been limited",
        sender="service-notice@gmail.com",
        display_name="PayPal Support",
        reply_to="attacker-inbox@proton.me",
        body="Dear customer, your account was limited due to unauthorized activity. Click here to confirm identity."
    )
    assert result["risk_level"] in ("High", "Critical")
    ind_names = [i["name"] for i in result["indicators"]]
    assert any("Display Name Impersonation" in n for n in ind_names)
    assert any("Reply-To Domain Mismatch" in n for n in ind_names)


def test_email_auth_no_fabrication():
    # When headers not provided, it must state unverified and not fabricate SPF PASS
    auth = parse_email_auth_headers("")
    assert auth["headers_provided"] is False
    assert "Unverified" in auth["spf"]
    assert "Unverified" in auth["dkim"]
    assert "Unverified" in auth["dmarc"]
