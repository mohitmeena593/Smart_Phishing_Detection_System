import re
import uuid
from typing import Dict, Any, List, Tuple
from datetime import datetime, timezone
from backend.app.services.feature_extractor import extract_url_features
from backend.app.services.threat_intel import lookup_threat_intelligence
from backend.app.services.ollama_service import generate_llm_explanation

URL_REGEX = re.compile(
    r"(?:https?://|www\.)[^\s<>\"'{}|\\^`\[\]]+"
)

# Urgent / Threatening Patterns
URGENT_PATTERNS = [
    (r"\b(?:account|card|access)\s+(?:is\s+|has\s+been\s+|will\s+be\s+)?(?:blocked|suspended|disabled|frozen|locked|terminated)\b", "Account Suspension Threat", "high"),
    (r"\b(?:immediate|urgently|urgent|action required|within\s+\d+\s*(?:hours|mins|minutes))\b", "Urgency Pressure", "medium"),
    (r"\b(?:electricity|power|sim|service)\s+(?:is\s+|will\s+be\s+)?(?:disconnected|cutoff|expire|deactivated)\b", "Utility/Service Cutoff Threat", "high"),
    (r"\b(?:police|legal\s+action|court|arrest|warrant|fine)\b", "Legal / Law Enforcement Coercion", "high"),
]

# Credential & OTP Theft Patterns
CREDENTIAL_PATTERNS = [
    (r"\b(?:share|send|provide|enter|confirm)\s+(?:the\s+|your\s+)?(?:otp|one[- ]time[- ]password|pin|cvv|password)\b", "OTP / Password Harvesting", "critical"),
    (r"\b(?:update|verify|confirm)\s+(?:the\s+|your\s+)?(?:kyc|pan|aadhaar|bank\s+details|ssn)\b", "Identity / KYC Theft Solicitation", "critical"),
]

# Scam / Reward / Lottery Patterns
SCAM_REWARD_PATTERNS = [
    (r"\b(?:congratulations|winner|you\s+won|lottery|lucky\s+draw|prize|jackpot)\b", "Fake Prize / Lottery Bait", "high"),
    (r"\b(?:claim\s+(?:refund|cashback|bonus|reward|gift\s+card))\b", "Financial Bait / Cashback Lure", "high"),
    (r"\b(?:crypto|bitcoin|eth|doubler|guaranteed\s+profit)\b", "Cryptocurrency Investment Scam", "high"),
]

# Suspicious Payment Instructions
PAYMENT_PATTERNS = [
    (r"\b(?:pay\s+now|scan\s+qr|deposit\s+amount|transfer\s+immediately)\b", "Urgent Payment Instruction", "medium"),
    (r"\b(?:gift\s+card|steam\s+card|apple\s+gift|itunes)\s+to\s+pay\b", "Untraceable Gift Card Payment", "critical"),
]


async def analyze_message_content(
    text: str,
    sender_info: str = None
) -> Dict[str, Any]:
    """
    Analyze SMS, WhatsApp, and copied messages for phishing, scam indicators, and malicious links.
    """
    indicators: List[Dict[str, str]] = []
    suspicious_phrases: List[str] = []
    score = 0.0

    # 1. Extract embedded URLs
    found_urls = URL_REGEX.findall(text)
    analyzed_links: List[Dict[str, Any]] = []

    for link in set(found_urls):
        norm_link = link if link.startswith("http") else "http://" + link
        features, url_inds = extract_url_features(norm_link)
        intel, intel_inds, _ = await lookup_threat_intelligence(norm_link)
        
        has_phish = bool(features.get("has_brand_impersonation") or features.get("is_ip_domain") or intel.get("matched"))
        analyzed_links.append({
            "url": link,
            "suspicious": has_phish or len(url_inds) > 0,
            "indicators": [i["name"] for i in url_inds + intel_inds]
        })

        if intel.get("matched"):
            indicators.append({
                "category": "Embedded Link",
                "severity": "critical",
                "name": "Malicious Link Detected in Message",
                "description": f"URL '{link}' matches known phishing/threat intelligence databases.",
                "evidence": link
            })
            score += 45.0
        elif has_phish:
            indicators.append({
                "category": "Embedded Link",
                "severity": "high",
                "name": "Deceptive Link Detected in Message",
                "description": f"Extracted link '{link}' displays brand impersonation or obfuscation.",
                "evidence": link
            })
            score += 30.0
        elif len(url_inds) > 0:
            score += 15.0

    # 2. Urgent / Coercive Language
    for pat, name, sev in URGENT_PATTERNS:
        matches = re.findall(pat, text, re.IGNORECASE)
        if matches:
            suspicious_phrases.extend(matches)
            indicators.append({
                "category": "Psychological Manipulation",
                "severity": sev,
                "name": name,
                "description": f"Detected urgency tactic: '{matches[0]}'. Phishing attacks exploit fear to rush victims.",
                "evidence": matches[0]
            })
            score += 20.0 if sev == "high" else 10.0

    # 3. Credential / OTP Theft
    for pat, name, sev in CREDENTIAL_PATTERNS:
        matches = re.findall(pat, text, re.IGNORECASE)
        if matches:
            suspicious_phrases.extend(matches)
            indicators.append({
                "category": "Credential Harvesting",
                "severity": sev,
                "name": name,
                "description": f"Message explicitly solicits sensitive authorization data: '{matches[0]}'. Legitimate banks never request OTPs or PINs via text.",
                "evidence": matches[0]
            })
            score += 35.0

    # 4. Scam Rewards & Financial Lures
    for pat, name, sev in SCAM_REWARD_PATTERNS:
        matches = re.findall(pat, text, re.IGNORECASE)
        if matches:
            suspicious_phrases.extend(matches)
            indicators.append({
                "category": "Social Engineering",
                "severity": sev,
                "name": name,
                "description": f"Detected unsolicited prize or financial lure: '{matches[0]}'.",
                "evidence": matches[0]
            })
            score += 25.0

    # 5. Payment Pressure
    for pat, name, sev in PAYMENT_PATTERNS:
        matches = re.findall(pat, text, re.IGNORECASE)
        if matches:
            suspicious_phrases.extend(matches)
            indicators.append({
                "category": "Financial Demand",
                "severity": sev,
                "name": name,
                "description": f"Unusual payment demand: '{matches[0]}'.",
                "evidence": matches[0]
            })
            score += 20.0 if sev == "critical" else 10.0

    # Sender Analysis
    if sender_info:
        # Check if sender claims to be a bank or official entity from personal number
        if re.match(r"^\+?\d{10,14}$", sender_info.strip()):
            if any(k in text.lower() for k in ["bank", "support", "kyc", "customer care"]):
                indicators.append({
                    "category": "Sender Identity",
                    "severity": "medium",
                    "name": "Personal Phone Number Claiming Official Role",
                    "description": f"Sender '{sender_info}' is a personal phone number, yet message claims official corporate/banking communications.",
                    "evidence": sender_info
                })
                score += 15.0

    final_score = min(round(score, 1), 100.0)

    # Risk Classification
    if final_score >= 70.0:
        risk_level = "High"
        verdict = "Likely Phishing"
        rec_actions = [
            "DO NOT click any links or scan QR codes in this message.",
            "NEVER share OTPs, PINs, or card numbers with the sender.",
            "Block and report the sender number immediately in WhatsApp/SMS.",
            "Verify claims by contacting the company directly via their official app or website."
        ]
    elif final_score >= 35.0:
        risk_level = "Medium"
        verdict = "Suspicious"
        rec_actions = [
            "Do not respond or engage with the sender.",
            "Avoid clicking links until verified.",
            "Confirm the message through independent official channels."
        ]
    else:
        risk_level = "Low"
        verdict = "No Malicious Indicators Detected"
        rec_actions = [
            "No severe scam or credential harvesting patterns were detected.",
            "Remember: Legitimate institutions will never ask for your confidential security PIN."
        ]

    # Generate AI / Grounded Explanation
    preview_target = text[:60] + "..." if len(text) > 60 else text
    ai_text, is_ai, model_used = await generate_llm_explanation(
        scan_type="message",
        target=preview_target,
        verdict=verdict,
        risk_level=risk_level,
        risk_score=final_score,
        indicators=indicators,
        unverified_checks=[]
    )

    return {
        "scan_id": str(uuid.uuid4()),
        "scan_type": "message",
        "target_preview": preview_target,
        "risk_level": risk_level,
        "risk_score": final_score,
        "verdict": verdict,
        "extracted_urls": analyzed_links,
        "suspicious_phrases": list(set(suspicious_phrases)),
        "indicators": indicators,
        "recommended_actions": rec_actions,
        "ai_explanation": ai_text,
        "ai_available": is_ai,
        "ai_model": model_used,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
