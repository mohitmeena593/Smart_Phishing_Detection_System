from typing import Dict, Any, List, Tuple


def calculate_risk_assessment(
    url: str,
    layer1_features: Dict[str, Any],
    layer1_indicators: List[Dict[str, str]],
    layer2_data: Dict[str, Any],
    layer2_indicators: List[Dict[str, str]],
    layer2_unverified: List[str],
    ml_prob: float,
    layer3_indicators: List[Dict[str, str]],
    threat_intel_data: Dict[str, Any],
    layer4_indicators: List[Dict[str, str]]
) -> Tuple[str, float, str, List[str]]:
    """
    Aggregate evidence across all 5 layers into a documented, evidence-grounded risk score.
    Returns: (risk_level, risk_score, verdict, recommended_actions)
    """
    score = 0.0
    recommended_actions: List[str] = []

    # 1. Deterministic Overrides: Threat Intelligence Match
    if threat_intel_data.get("matched"):
        risk_level = "Critical"
        verdict = "Known Malicious"
        risk_score = 98.0
        recommended_actions.extend([
            "DO NOT navigate to this website or enter any credentials.",
            "Block this domain at firewall / DNS filtering level immediately.",
            "If credentials or payment information was entered previously, change passwords and alert your security team."
        ])
        return risk_level, risk_score, verdict, recommended_actions

    # 2. SSRF or Private IP Blocking Override
    for ind in layer2_indicators:
        if ind.get("name") == "SSRF Prohibited Destination Blocked":
            return "Critical", 100.0, "Known Malicious", [
                "Target attempts to reach internal/private network infrastructure.",
                "Blocked by security perimeter to prevent Server-Side Request Forgery."
            ]

    # 3. Layer 1 Scoring (Lexical / Structural, max 40 pts)
    l1_points = 0.0
    if layer1_features.get("has_brand_impersonation"):
        l1_points += 25.0
    if layer1_features.get("is_ip_domain"):
        l1_points += 20.0
    if layer1_features.get("is_punycode"):
        l1_points += 20.0
    if layer1_features.get("has_at_symbol"):
        l1_points += 15.0
    if layer1_features.get("has_suspicious_tld"):
        l1_points += 15.0
    if layer1_features.get("subdomain_count", 0) >= 3:
        l1_points += 10.0
    if layer1_features.get("sensitive_keyword_count", 0) >= 2:
        l1_points += 10.0
    if layer1_features.get("has_port_anomaly"):
        l1_points += 10.0
    if not layer1_features.get("is_https"):
        l1_points += 5.0
    score += min(l1_points, 40.0)

    # 4. Layer 2 Scoring (Deterministic Network/SSL, max 30 pts)
    l2_points = 0.0
    for ind in layer2_indicators:
        sev = ind.get("severity")
        if sev == "high":
            l2_points += 20.0
        elif sev == "medium":
            l2_points += 10.0
    score += min(l2_points, 30.0)

    # 5. Layer 3 Scoring (Machine Learning Probability, max 30 pts)
    # ML probability calibrated from Random Forest
    score += round(ml_prob * 30.0, 2)

    risk_score = min(round(score, 1), 100.0)

    # 6. Check for Inconclusive condition:
    # If DNS resolution failed AND there were no structural red flags
    dns_failed = not layer2_data.get("dns", {}).get("dns_verified", True)
    if dns_failed and l1_points == 0.0 and ml_prob < 0.3:
        return "Inconclusive", 0.0, "Inconclusive", [
            "The domain could not be resolved in public DNS records.",
            "Host may be defunct, newly provisioned, or unroutable.",
            "Re-scan once DNS records propagate."
        ]

    # 7. Classification Thresholds
    if risk_score >= 70.0 or (ml_prob >= 0.85 and layer1_features.get("has_brand_impersonation")):
        risk_level = "High"
        verdict = "Likely Phishing"
        recommended_actions.extend([
            "Exercise extreme caution; do not submit passwords, payment data, or OTP codes.",
            "Inspect the true domain name carefully to ensure it matches the official entity.",
            "Verify communications directly with the organization via verified phone or bookmark."
        ])
    elif risk_score >= 35.0:
        risk_level = "Medium"
        verdict = "Suspicious"
        recommended_actions.extend([
            "Review detected anomaly indicators before proceeding.",
            "Do not input confidential company or personal information.",
            "Inspect redirection destinations and certificate authenticity."
        ])
    else:
        risk_level = "Low"
        verdict = "No Malicious Indicators Detected"
        recommended_actions.extend([
            "No known malicious signatures or severe phishing indicators were found.",
            "Standard security hygiene: Always verify you are on the intended official domain before entering credentials."
        ])

    return risk_level, risk_score, verdict, recommended_actions
