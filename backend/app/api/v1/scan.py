import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Depends
from backend.app.models.schemas import (
    UrlScanRequest, MessageScanRequest, EmailScanRequest,
    ScanResponse, DetectionLayers, LayerDetail, IndicatorItem, ExtractedIdentifier
)
from backend.app.core.security import validate_url
from backend.app.core.database import save_scan_record
from backend.app.core.config import settings
from backend.app.services.feature_extractor import extract_url_features
from backend.app.services.security_checks import perform_security_checks
from backend.app.services.ml_detector import predict_url_phishing_probability
from backend.app.services.threat_intel import lookup_threat_intelligence
from backend.app.services.risk_engine import calculate_risk_assessment
from backend.app.services.ollama_service import generate_llm_explanation
from backend.app.services.message_scanner import analyze_message_content
from backend.app.services.email_scanner import analyze_email_content
from backend.app.services.identifier_extractor import extract_identifiers, mask_for_history

router = APIRouter(prefix="/scan", tags=["Phishing Scanners"])


@router.post("/url", response_model=ScanResponse)
async def scan_url_endpoint(request: UrlScanRequest):
    """
    Execute full 6-layer phishing detection on a submitted URL.
    """
    raw_url = request.url.strip()
    is_valid, val_err, parsed_components = validate_url(raw_url, allow_private=settings.ALLOW_PRIVATE_IPS)
    if not is_valid:
        raise HTTPException(status_code=400, detail=val_err)

    norm_url = parsed_components["normalized_url"]
    scan_id = str(uuid.uuid4())
    all_indicators: list[dict] = []
    unverified: list[str] = []

    # Layer 1: URL Feature Extraction
    l1_features, l1_indicators = extract_url_features(norm_url)
    all_indicators.extend(l1_indicators)

    # Layer 2: Deterministic Network & Security Checks
    l2_unverified: list[str] = []  # initialised early to prevent UnboundLocalError when deep_check=False
    if request.deep_check:
        l2_data, l2_indicators, l2_unverified = await perform_security_checks(
            norm_url, allow_private=settings.ALLOW_PRIVATE_IPS
        )
        all_indicators.extend(l2_indicators)
        unverified.extend(l2_unverified)
    else:
        l2_data = {"skipped": True}
        l2_indicators = []
        unverified.append("Network & SSL verification skipped by user request")

    # Layer 3: Machine Learning Model
    ml_prob, l3_indicators, ml_debug = predict_url_phishing_probability(norm_url, l1_features)
    all_indicators.extend(l3_indicators)

    # Layer 4: Threat Intelligence Lookup
    intel_data, l4_indicators, l4_unverified = await lookup_threat_intelligence(norm_url)
    all_indicators.extend(l4_indicators)
    unverified.extend(l4_unverified)

    # Layer 5: Risk Engine & Evidence Aggregation
    risk_level, risk_score, verdict, recommended_actions = calculate_risk_assessment(
        url=norm_url,
        layer1_features=l1_features,
        layer1_indicators=l1_indicators,
        layer2_data=l2_data,
        layer2_indicators=l2_indicators,
        layer2_unverified=l2_unverified if request.deep_check else [],
        ml_prob=ml_prob,
        layer3_indicators=l3_indicators,
        threat_intel_data=intel_data,
        layer4_indicators=l4_indicators
    )

    # Layer 6: Local AI / Grounded Explanation
    ai_text, is_ai_generated, model_used = await generate_llm_explanation(
        scan_type="url",
        target=norm_url,
        verdict=verdict,
        risk_level=risk_level,
        risk_score=risk_score,
        indicators=all_indicators,
        unverified_checks=unverified
    )

    # Layer Breakdown Details for Transparency
    layers_payload = DetectionLayers(
        layer1_lexical=LayerDetail(
            name="Layer 1: Lexical & Structural",
            status="flagged" if l1_indicators else "passed",
            score_impact=min(len(l1_indicators) * 10.0, 40.0),
            summary=f"Extracted {len(l1_features)} features; {len(l1_indicators)} anomaly indicators flagged.",
            data=l1_features
        ),
        layer2_security=LayerDetail(
            name="Layer 2: Network & Deterministic Checks",
            status="flagged" if l2_indicators else ("unverified" if unverified else "passed"),
            score_impact=min(len(l2_indicators) * 15.0, 30.0),
            summary=(
                f"DNS verified: {l2_data.get('dns', {}).get('dns_verified', False)}. "
                + ("TLS: Not applicable (HTTP URL — no TLS certificate)."
                   if l2_data.get('tls', {}).get('not_applicable')
                   else f"SSL valid: {l2_data.get('tls', {}).get('valid', False)}.")
            ),
            data=l2_data
        ),
        layer3_ml=LayerDetail(
            name="Layer 3: Machine Learning Model",
            status="flagged" if ml_prob >= 0.50 else "passed",
            score_impact=round(ml_prob * 30.0, 1),
            summary=f"Random Forest model calibrated probability: {ml_prob * 100:.1f}%.",
            data={"calibrated_probability": ml_prob, **ml_debug}
        ),
        layer4_threat_intel=LayerDetail(
            name="Layer 4: Threat Intelligence",
            status=(
                "failed" if intel_data.get("matched")
                else ("not_configured" if not (settings.SAFE_BROWSING_API_KEY and settings.SAFE_BROWSING_API_KEY.strip())
                      else "passed")
            ),
            score_impact=98.0 if intel_data.get("matched") else 0.0,
            summary=f"Threat match: {intel_data.get('matched', False)} ({intel_data.get('provider', 'Curated')}).",
            data=intel_data
        ),
        layer5_risk_engine=LayerDetail(
            name="Layer 5: Evidence Aggregator",
            status=risk_level.lower(),
            score_impact=risk_score,
            summary=f"Aggregated score: {risk_score}/100. Verdict: {verdict}.",
            data={"score": risk_score, "level": risk_level, "verdict": verdict}
        ),
        layer6_ai_explanation=LayerDetail(
            name="Layer 6: Local AI Explanation",
            status="passed" if is_ai_generated else "unverified",
            score_impact=0.0,
            summary=f"Model: {model_used or 'Deterministic Fallback'}. Online: {is_ai_generated}.",
            data={"ai_model": model_used, "is_ai_generated": is_ai_generated}
        )
    )

    created_iso = datetime.now(timezone.utc).isoformat()
    resp = ScanResponse(
        scan_id=scan_id,
        scan_type="url",
        target_preview=norm_url,
        risk_level=risk_level,
        risk_score=risk_score,
        verdict=verdict,
        indicators=[IndicatorItem(**i) for i in all_indicators],
        unverified_checks=unverified,
        ai_explanation=ai_text,
        ai_available=is_ai_generated,
        ai_model=model_used,
        recommended_actions=recommended_actions,
        layers=layers_payload,
        extracted_identifiers=[
            ExtractedIdentifier(**ei)
            for ei in extract_identifiers(norm_url, source_label="url")
        ],
        created_at=created_iso
    )

    # Save to history with privacy protection
    try:
        await save_scan_record(
            scan_id=scan_id,
            scan_type="url",
            target_preview=norm_url,
            risk_level=risk_level,
            risk_score=risk_score,
            verdict=verdict,
            indicators_count=len(all_indicators),
            summary=f"Risk Score: {risk_score}/100 | {verdict}",
            details=resp.model_dump(),
            is_masked=False
        )
    except Exception as e:
        print(f"[!] Warning: Failed to record scan history: {e}")

    return resp


@router.post("/message", response_model=ScanResponse)
async def scan_message_endpoint(request: MessageScanRequest):
    """
    Scan SMS, WhatsApp, or pasted text message for social engineering,
    urgency tactics, and embedded malicious links.
    """
    result = await analyze_message_content(
        text=request.content,
        sender_info=request.sender_info
    )

    # Build a fully-typed ScanResponse with a simplified 4-layer breakdown
    # (message scans do not perform network checks, so only relevant layers appear)
    ind_count = len(result["indicators"])
    layers_payload = DetectionLayers(
        layer1_lexical=LayerDetail(
            name="Layer 1: NLP Pattern Analysis",
            status="flagged" if ind_count > 0 else "passed",
            score_impact=min(ind_count * 10.0, 50.0),
            summary=f"Scanned message for urgency cues, credential harvesting, scam patterns, and payment pressure. {ind_count} indicator(s) flagged.",
            data={"suspicious_phrases": result.get("suspicious_phrases", [])}
        ),
        layer2_security=LayerDetail(
            name="Layer 2: Embedded Link Analysis",
            status="flagged" if any(l.get("suspicious") for l in result.get("extracted_urls", [])) else "passed",
            score_impact=0.0,
            summary=f"{len(result.get('extracted_urls', []))} link(s) extracted and checked for brand impersonation, IP domains, and threat feeds.",
            data={"extracted_urls": result.get("extracted_urls", [])}
        ),
        layer3_ml=LayerDetail(
            name="Layer 3: Sender Identity Check",
            status="passed" if request.sender_info and request.sender_info.strip() else "unverified",
            score_impact=0.0,
            summary=(
                "Sender number cross-checked against official entity patterns."
                if request.sender_info and request.sender_info.strip()
                else "Sender identifier not provided. Format validation and entity cross-check could not be performed."
            ),
            data={"sender_provided": bool(request.sender_info and request.sender_info.strip())}
        ),
        layer4_threat_intel=LayerDetail(
            name="Layer 4: Risk Engine",
            status=result["risk_level"].lower(),
            score_impact=result["risk_score"],
            summary=f"Aggregated score: {result['risk_score']}/100. Verdict: {result['verdict']}.",
            data={"score": result["risk_score"], "level": result["risk_level"], "verdict": result["verdict"]}
        ),
        layer5_risk_engine=LayerDetail(
            name="Layer 5: Evidence Aggregator",
            status=result["risk_level"].lower(),
            score_impact=result["risk_score"],
            summary=f"Final risk level: {result['risk_level']}.",
            data={}
        ),
        layer6_ai_explanation=LayerDetail(
            name="Layer 6: Local AI Explanation",
            status="passed" if result.get("ai_available") else "unverified",
            score_impact=0.0,
            summary=f"Model: {result.get('ai_model') or 'Deterministic Fallback'}. Online: {result.get('ai_available', False)}.",
            data={"ai_model": result.get("ai_model"), "is_ai_generated": result.get("ai_available", False)}
        )
    )

    resp = ScanResponse(
        scan_id=result["scan_id"],
        scan_type="message",
        target_preview=result["target_preview"],
        risk_level=result["risk_level"],
        risk_score=result["risk_score"],
        verdict=result["verdict"],
        indicators=[IndicatorItem(**i) for i in result["indicators"]],
        unverified_checks=[],
        ai_explanation=result.get("ai_explanation"),
        ai_available=result.get("ai_available", False),
        ai_model=result.get("ai_model"),
        recommended_actions=result["recommended_actions"],
        layers=layers_payload,
        extracted_identifiers=[
            ExtractedIdentifier(**ei)
            for ei in extract_identifiers(request.content, source_label="message_content")
        ],
        created_at=result["created_at"]
    )

    # Save privacy-masked entry to history
    masked_preview = request.content[:40] + "..." if len(request.content) > 40 else request.content
    try:
        await save_scan_record(
            scan_id=resp.scan_id,
            scan_type="message",
            target_preview=masked_preview,
            risk_level=resp.risk_level,
            risk_score=resp.risk_score,
            verdict=resp.verdict,
            indicators_count=len(resp.indicators),
            summary=f"Risk Score: {resp.risk_score}/100 | {resp.verdict}",
            details=resp.model_dump(),
            is_masked=True
        )
    except Exception as e:
        print(f"[!] Warning: Failed to record message scan history: {e}")

    return resp


@router.post("/email", response_model=ScanResponse)
async def scan_email_endpoint(request: EmailScanRequest):
    """
    Analyze pasted email headers and content for sender spoofing,
    display name impersonation, authentication violations, and threats.
    """
    result = await analyze_email_content(
        subject=request.subject,
        sender=request.sender,
        body=request.body,
        display_name=request.display_name,
        reply_to=request.reply_to,
        raw_headers=request.raw_headers
    )

    ind_count = len(result["indicators"])
    auth = result.get("auth_results", {})
    auth_summary = (
        f"SPF: {auth.get('spf','?')} | DKIM: {auth.get('dkim','?')} | DMARC: {auth.get('dmarc','?')}"
        if auth.get("headers_provided") else "Authentication headers not provided."
    )

    layers_payload = DetectionLayers(
        layer1_lexical=LayerDetail(
            name="Layer 1: Sender & Header Analysis",
            status="flagged" if any(i["category"] == "Sender Identity" for i in result["indicators"]) else "passed",
            score_impact=min(ind_count * 10.0, 50.0),
            summary=f"Checked display name spoofing, reply-to mismatch, and freemail abuse. {ind_count} indicator(s) flagged.",
            data={"auth_results": auth}
        ),
        layer2_security=LayerDetail(
            name="Layer 2: SPF / DKIM / DMARC Verification",
            status=(
                "flagged" if any(i["category"] == "Authentication" for i in result["indicators"])
                else ("unverified" if not auth.get("headers_provided") else "passed")
            ),
            score_impact=0.0,
            summary=auth_summary,
            data=auth
        ),
        layer3_ml=LayerDetail(
            name="Layer 3: Embedded Link & Attachment Analysis",
            status="flagged" if any(l.get("suspicious") for l in result.get("extracted_urls", [])) else "passed",
            score_impact=0.0,
            summary=f"{len(result.get('extracted_urls', []))} link(s) scanned for phishing patterns, brand impersonation, and threat feeds.",
            data={"extracted_urls": result.get("extracted_urls", [])}
        ),
        layer4_threat_intel=LayerDetail(
            name="Layer 4: Content & Urgency Pattern Analysis",
            status="flagged" if any(i["category"] == "Social Engineering" for i in result["indicators"]) else "passed",
            score_impact=0.0,
            summary="Scanned subject and body for urgency tactics, credential solicitation, and malware attachment references.",
            data={}
        ),
        layer5_risk_engine=LayerDetail(
            name="Layer 5: Evidence Aggregator",
            status=result["risk_level"].lower(),
            score_impact=result["risk_score"],
            summary=f"Aggregated score: {result['risk_score']}/100. Verdict: {result['verdict']}.",
            data={"score": result["risk_score"], "level": result["risk_level"], "verdict": result["verdict"]}
        ),
        layer6_ai_explanation=LayerDetail(
            name="Layer 6: Local AI Explanation",
            status="passed" if result.get("ai_available") else "unverified",
            score_impact=0.0,
            summary=f"Model: {result.get('ai_model') or 'Deterministic Fallback'}. Online: {result.get('ai_available', False)}.",
            data={"ai_model": result.get("ai_model"), "is_ai_generated": result.get("ai_available", False)}
        )
    )

    resp = ScanResponse(
        scan_id=result["scan_id"],
        scan_type="email",
        target_preview=result["target_preview"],
        risk_level=result["risk_level"],
        risk_score=result["risk_score"],
        verdict=result["verdict"],
        indicators=[IndicatorItem(**i) for i in result["indicators"]],
        unverified_checks=result.get("unverified_checks", []),
        ai_explanation=result.get("ai_explanation"),
        ai_available=result.get("ai_available", False),
        ai_model=result.get("ai_model"),
        recommended_actions=result["recommended_actions"],
        layers=layers_payload,
        extracted_identifiers=[
            ExtractedIdentifier(**ei)
            for ei in extract_identifiers(
                f"{request.subject}\n{request.sender}\n{request.body}",
                source_label="email_content"
            )
        ],
        created_at=result["created_at"]
    )

    # Save privacy-masked entry to history
    masked_preview = f"Subject: {request.subject[:35]} (From: {request.sender})"
    try:
        await save_scan_record(
            scan_id=resp.scan_id,
            scan_type="email",
            target_preview=masked_preview,
            risk_level=resp.risk_level,
            risk_score=resp.risk_score,
            verdict=resp.verdict,
            indicators_count=len(resp.indicators),
            summary=f"Risk Score: {resp.risk_score}/100 | {resp.verdict}",
            details=resp.model_dump(),
            is_masked=True
        )
    except Exception as e:
        print(f"[!] Warning: Failed to record email scan history: {e}")

    return resp
