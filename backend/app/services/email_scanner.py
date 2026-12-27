import re
import uuid
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime, timezone
from backend.app.services.feature_extractor import extract_url_features, SENSITIVE_KEYWORDS
from backend.app.services.threat_intel import lookup_threat_intelligence
from backend.app.services.ollama_service import generate_llm_explanation

URL_REGEX = re.compile(r"(?:https?://|www\.)[^\s<>\"'{}|\\^`\[\]]+")

SUSPICIOUS_EXTENSIONS = [
    r"\.exe\b", r"\.scr\b", r"\.iso\b", r"\.vbs\b", r"\.bat\b", r"\.cmd\b",
    r"\.zip\.exe\b", r"\.pdf\.exe\b", r"\.xlsm\b", r"\.docm\b"
]

COMMON_FREEMAIL_DOMAINS = {
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "proton.me", "protonmail.com", "mail.com", "aol.com"
}

KNOWN_ORGANIZATIONS = {
    "paypal": "paypal.com",
    "apple": "apple.com",
    "microsoft": "microsoft.com",
    "google": "google.com",
    "amazon": "amazon.com",
    "netflix": "netflix.com",
    "chase": "chase.com",
    "bank of america": "bankofamerica.com",
    "wells fargo": "wellsfargo.com",
    "fedex": "fedex.com",
    "dhl": "dhl.com",
    "ups": "ups.com"
}


def parse_email_auth_headers(headers_text: str) -> Dict[str, Any]:
    """
    Parse SPF, DKIM, and DMARC from raw email headers if provided.
    Does NOT fabricate results if headers are missing.
    """
    if not headers_text or not headers_text.strip():
        return {
            "headers_provided": False,
            "spf": "Not Provided / Unverified",
            "dkim": "Not Provided / Unverified",
            "dmarc": "Not Provided / Unverified"
        }

    lower_h = headers_text.lower()
    
    spf = "Unverified"
    if "spf=pass" in lower_h or "received-spf: pass" in lower_h:
        spf = "PASS"
    elif "spf=fail" in lower_h or "received-spf: fail" in lower_h or "spf=softfail" in lower_h:
        spf = "FAIL / SOFTFAIL"

    dkim = "Unverified"
    if "dkim=pass" in lower_h:
        dkim = "PASS"
    elif "dkim=fail" in lower_h:
        dkim = "FAIL"

    dmarc = "Unverified"
    if "dmarc=pass" in lower_h:
        dmarc = "PASS"
    elif "dmarc=fail" in lower_h:
        dmarc = "FAIL"

    return {
        "headers_provided": True,
        "spf": spf,
        "dkim": dkim,
        "dmarc": dmarc
    }


async def analyze_email_content(
    subject: str,
    sender: str,
    body: str,
    display_name: Optional[str] = None,
    reply_to: Optional[str] = None,
    raw_headers: Optional[str] = None
) -> Dict[str, Any]:
    """
    Analyze email attributes, display name spoofing, reply-to mismatches,
    content urgency, attachments, and embedded URLs.
    """
    indicators: List[Dict[str, str]] = []
    unverified_checks: List[str] = []
    score = 0.0

    sender_clean = sender.strip().lower()
    sender_domain = sender_clean.split("@")[-1] if "@" in sender_clean else ""

    # 1. Display Name Spoofing Detection
    if display_name:
        dn_clean = display_name.strip().lower()
        for org, expected_domain in KNOWN_ORGANIZATIONS.items():
            if org in dn_clean:
                # Display name claims to be official brand, but sender email is not
                if sender_domain != expected_domain and not sender_domain.endswith(f".{expected_domain}"):
                    indicators.append({
                        "category": "Sender Identity",
                        "severity": "critical",
                        "name": f"Display Name Impersonation ({org.capitalize()})",
                        "description": f"Display name claims '{display_name}', but email is dispatched from '{sender_clean}'.",
                        "evidence": f"Claim: {display_name} | Actual: {sender_clean}"
                    })
                    score += 40.0
                    break

        if sender_domain in COMMON_FREEMAIL_DOMAINS and any(kw in dn_clean for kw in ["support", "security", "team", "billing", "desk", "service"]):
            indicators.append({
                "category": "Sender Identity",
                "severity": "high",
                "name": "Corporate Role Using Free Webmail",
                "description": f"Display name implies corporate administration ('{display_name}'), but originates from free webmail provider '{sender_domain}'.",
                "evidence": f"{display_name} <{sender_clean}>"
            })
            score += 25.0

    # 2. Reply-To Mismatch
    if reply_to:
        reply_clean = reply_to.strip().lower()
        reply_domain = reply_clean.split("@")[-1] if "@" in reply_clean else ""
        if reply_domain and sender_domain and reply_domain != sender_domain:
            indicators.append({
                "category": "Header Anomaly",
                "severity": "high",
                "name": "Reply-To Domain Mismatch",
                "description": f"Replies will be routed to '{reply_clean}', differing from sender domain '{sender_domain}'.",
                "evidence": f"From: {sender_clean} != Reply-To: {reply_clean}"
            })
            score += 25.0

    # 3. SPF / DKIM / DMARC Header Verification
    auth_results = parse_email_auth_headers(raw_headers or "")
    if auth_results["headers_provided"]:
        if "FAIL" in auth_results["spf"]:
            indicators.append({
                "category": "Authentication",
                "severity": "high",
                "name": "SPF Validation Failed",
                "description": f"Sending server failed SPF authentication: {auth_results['spf']}.",
                "evidence": auth_results['spf']
            })
            score += 25.0
        if "FAIL" in auth_results["dmarc"]:
            indicators.append({
                "category": "Authentication",
                "severity": "high",
                "name": "DMARC Policy Violation",
                "description": "Message failed DMARC alignment check, indicating spoofed sender address.",
                "evidence": auth_results['dmarc']
            })
            score += 30.0
    else:
        unverified_checks.append("Email Authentication (SPF/DKIM/DMARC headers not provided by user)")

    # 4. Embedded URL Extraction & Analysis
    combined_text = f"{subject}\n{body}"
    urls = set(URL_REGEX.findall(combined_text))
    analyzed_links: List[Dict[str, Any]] = []

    for link in urls:
        norm_link = link if link.startswith("http") else "http://" + link
        features, url_inds = extract_url_features(norm_link)
        intel, intel_inds, _ = await lookup_threat_intelligence(norm_link)

        # Determine whether this link is suspicious:
        # - Brand impersonation or IP domain: strong structural signal
        # - Threat feed match: definitive confirmation
        # - Multiple sensitive credential/action keywords anywhere in a non-HTTPS link: contextual signal.
        #   NOTE: feature_extractor counts keywords in path+query only. In an email context, keywords
        #   in the hostname (e.g. account-security.login.verify-now.example.com) are equally relevant,
        #   so we scan the full URL string instead of relying on the path-scoped feature count.
        has_structural = bool(features.get("has_brand_impersonation") or features.get("is_ip_domain"))
        has_intel_match = bool(intel.get("matched"))
        full_url_keyword_count = sum(1 for kw in SENSITIVE_KEYWORDS if kw in norm_link.lower())
        has_suspicious_keywords = (
            not features.get("is_https")
            and full_url_keyword_count >= 2
        )
        is_susp = has_structural or has_intel_match or has_suspicious_keywords

        link_indicator_names = [i["name"] for i in url_inds + intel_inds]
        analyzed_links.append({
            "url": link,
            "suspicious": is_susp,
            "indicators": link_indicator_names
        })

        if has_intel_match:
            indicators.append({
                "category": "Body Link",
                "severity": "critical",
                "name": "Known Malicious URL in Email Body",
                "description": f"Link '{link}' matched verified threat feed records.",
                "evidence": link
            })
            score += 45.0
        elif has_structural:
            indicators.append({
                "category": "Body Link",
                "severity": "high",
                "name": "Deceptive URL Embedded in Email",
                "description": f"Email body link '{link}' exhibits brand impersonation or direct IP structure.",
                "evidence": link
            })
            score += 30.0
        elif has_suspicious_keywords:
            indicators.append({
                "category": "Body Link",
                "severity": "medium",
                "name": "Suspicious Login/Credential Link in Email",
                "description": (
                    f"Embedded link '{link}' uses HTTP (not HTTPS) and contains "
                    f"{full_url_keyword_count} credential/action keyword(s) "
                    "(e.g. login, verify, account-security) commonly found in phishing lure URLs."
                ),
                "evidence": link
            })
            score += 20.0

    # 5. Suspicious Attachment References
    for ext_pat in SUSPICIOUS_EXTENSIONS:
        matches = re.findall(ext_pat, body, re.IGNORECASE)
        if matches:
            indicators.append({
                "category": "Malware Vector",
                "severity": "critical",
                "name": f"Suspicious Executable/Script Attachment Reference ({matches[0]})",
                "description": f"Email references high-risk executable or archive file extension '{matches[0]}'.",
                "evidence": matches[0]
            })
            score += 35.0
            break

    # 6. Urgency & Credential Solicitation in Subject / Body
    combined_lower = combined_text.lower()
    URGENCY_KEYWORDS = [
        "password expired", "verify your account", "mailbox quota",
        "immediate action", "suspended account",
        # Broader patterns that also catch the reported test case
        "will be suspended", "access will be suspended", "account access",
        "account suspended", "verify now", "action required",
        "confirm your identity", "click here to verify", "update your information",
        "your account has been", "limited access", "unusual activity",
    ]
    matched_urgency = [kw for kw in URGENCY_KEYWORDS if kw in combined_lower]
    if matched_urgency:
        indicators.append({
            "category": "Social Engineering",
            "severity": "medium",
            "name": "Urgent Account Action Bait",
            "description": "Email subject/body uses pressure tactics threatening account loss or service interruption.",
            "evidence": subject
        })
        score += 15.0

    final_score = min(round(score, 1), 100.0)

    # Classification Thresholds
    if final_score >= 70.0:
        risk_level = "High"
        verdict = "Likely Phishing"
        rec_actions = [
            "DO NOT click any links, open attachments, or reply to this email.",
            "Report this email as phishing to your security administrator or mail provider.",
            "If credentials were provided, immediately reset passwords on legitimate portal.",
            "Never trust display names alone; inspect the full sender address domain."
        ]
    elif final_score >= 35.0:
        risk_level = "Medium"
        verdict = "Suspicious"
        rec_actions = [
            "Exercise caution; inspect sender address and reply-to discrepancies.",
            "Verify the request through a secondary, independent communication method.",
            "Do not download or extract attachments."
        ]
    else:
        risk_level = "Low"
        verdict = "No Malicious Indicators Detected"
        rec_actions = [
            "No prominent phishing indicators, brand spoofing, or malicious links identified.",
            "Always inspect URLs before typing corporate credentials."
        ]

    preview_target = f"Subject: {subject[:40]}... (From: {sender_clean})"
    ai_text, is_ai, model_used = await generate_llm_explanation(
        scan_type="email",
        target=preview_target,
        verdict=verdict,
        risk_level=risk_level,
        risk_score=final_score,
        indicators=indicators,
        unverified_checks=unverified_checks
    )

    return {
        "scan_id": str(uuid.uuid4()),
        "scan_type": "email",
        "target_preview": preview_target,
        "risk_level": risk_level,
        "risk_score": final_score,
        "verdict": verdict,
        "auth_results": auth_results,
        "extracted_urls": analyzed_links,
        "indicators": indicators,
        "unverified_checks": unverified_checks,
        "recommended_actions": rec_actions,
        "ai_explanation": ai_text,
        "ai_available": is_ai,
        "ai_model": model_used,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
