import json
from typing import Dict, Any, List, Tuple, Optional
import httpx
from backend.app.core.config import settings


async def check_ollama_status() -> Dict[str, Any]:
    """
    Check if the local Ollama server is running and query installed models.
    """
    base_url = settings.OLLAMA_BASE_URL.rstrip("/")
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            resp = await client.get(f"{base_url}/api/tags")
            if resp.status_code == 200:
                data = resp.json()
                models = [m.get("name") for m in data.get("models", [])]
                return {
                    "running": True,
                    "installed_models": models,
                    "active_model": settings.OLLAMA_MODEL,
                    "fallback_model": settings.OLLAMA_FALLBACK_MODEL,
                    "error": None
                }
            else:
                return {
                    "running": False,
                    "installed_models": [],
                    "active_model": settings.OLLAMA_MODEL,
                    "error": f"Ollama HTTP {resp.status_code}"
                }
    except Exception as e:
        return {
            "running": False,
            "installed_models": [],
            "active_model": settings.OLLAMA_MODEL,
            "error": "Ollama service offline or not reachable on 127.0.0.1:11434"
        }


def generate_deterministic_explanation(
    scan_type: str,
    target: str,
    verdict: str,
    risk_level: str,
    risk_score: float,
    indicators: List[Dict[str, str]],
    unverified_checks: List[str]
) -> str:
    """
    Deterministic evidence synthesis when Ollama local LLM is offline or uninstalled.
    Guarantees zero hallucinations and complete explainability.
    """
    lines = []
    lines.append(f"Security Assessment for {scan_type.upper()}: {verdict.upper()} (Risk Score: {risk_score}/100, Level: {risk_level}).")
    lines.append("")

    if indicators:
        lines.append(f"The automated detection engine identified {len(indicators)} significant risk factor(s):")
        for i, ind in enumerate(indicators, 1):
            evidence_str = f" [Evidence: {ind['evidence']}]" if ind.get("evidence") else ""
            lines.append(f"{i}. [{ind.get('severity', 'info').upper()}] {ind.get('name')}: {ind.get('description')}{evidence_str}")
    else:
        lines.append("No active malicious indicators or brand impersonation attempts were detected across lexical, structural, and heuristic inspection layers.")

    if unverified_checks:
        lines.append("")
        lines.append(f"Note on uncompleted inspections: {'; '.join(unverified_checks)}.")

    lines.append("")
    if risk_level in ("Critical", "High"):
        lines.append("CONCLUSION: High probability of phishing or credential theft. Interacting with this content or entering sensitive data poses severe security risk.")
    elif risk_level == "Medium":
        lines.append("CONCLUSION: Multiple suspicious indicators present. Exercise caution and verify destination through an out-of-band communication channel.")
    elif risk_level == "Inconclusive":
        lines.append("CONCLUSION: Target could not be definitively validated due to unresolvable network records. Treat with caution until verified.")
    else:
        lines.append("CONCLUSION: Target matches known legitimate patterns. Always maintain standard cybersecurity awareness.")

    return "\n".join(lines)


async def generate_llm_explanation(
    scan_type: str,
    target: str,
    verdict: str,
    risk_level: str,
    risk_score: float,
    indicators: List[Dict[str, str]],
    unverified_checks: List[str]
) -> Tuple[str, bool, Optional[str]]:
    """
    Layer 6: Generate an explanation using local Ollama LLM (Llama 3.2 3B / Phi-3 Mini).
    Strictly grounded in verified evidence. Falls back to deterministic engine if Ollama is unavailable.
    Returns: (explanation_text, is_ai_generated, model_name_used)
    """
    ollama_info = await check_ollama_status()
    if not ollama_info.get("running"):
        # Graceful deterministic fallback
        fallback_text = (
            "[AI Engine Status: Local Ollama offline. Displaying deterministic security analysis]\n\n" +
            generate_deterministic_explanation(
                scan_type, target, verdict, risk_level, risk_score, indicators, unverified_checks
            )
        )
        return fallback_text, False, None

    installed = ollama_info.get("installed_models", [])
    model_to_use = settings.OLLAMA_MODEL
    # Check if primary model is installed; if not, check fallback
    if model_to_use not in installed:
        if settings.OLLAMA_FALLBACK_MODEL in installed:
            model_to_use = settings.OLLAMA_FALLBACK_MODEL
        else:
            fallback_text = (
                f"[AI Engine Status: Ollama running, but '{model_to_use}' not downloaded. "
                f"Run 'ollama pull {model_to_use}' to activate LLM explanations]\n\n" +
                generate_deterministic_explanation(
                    scan_type, target, verdict, risk_level, risk_score, indicators, unverified_checks
                )
            )
            return fallback_text, False, None

    # Construct strictly grounded prompt
    evidence_bullets = "\n".join(
        [f"- [{ind.get('severity', 'medium')}] {ind.get('name')}: {ind.get('description')} (Evidence: {ind.get('evidence', 'N/A')})"
         for ind in indicators]
    ) if indicators else "None detected."

    unverified_str = ", ".join(unverified_checks) if unverified_checks else "All primary checks completed."

    system_prompt = (
        "You are an expert cybersecurity triage analyst. Your task is to provide a concise, factual 2-3 paragraph explanation of the security scan results for a user.\n"
        "STRICT GROUNDING RULES:\n"
        "1. Base your explanation SOLELY on the verified evidence and indicators provided below.\n"
        "2. NEVER hallucinate or invent domain registration dates, DNS records, certificate details, or threat intelligence findings not present in the evidence.\n"
        "3. Do not declare a site 'guaranteed safe'.\n"
        "4. Clearly describe what makes the target risky or benign, and provide actionable security precautions."
    )

    user_prompt = f"""Target Type: {scan_type}
Target Analyzed: {target}
Assigned Verdict: {verdict}
Risk Score: {risk_score}/100 (Level: {risk_level})

Verified Indicators:
{evidence_bullets}

Unverified Checks:
{unverified_str}

Please generate a professional, clear, evidence-grounded cybersecurity explanation for the user."""

    base_url = settings.OLLAMA_BASE_URL.rstrip("/")
    try:
        async with httpx.AsyncClient(timeout=settings.OLLAMA_TIMEOUT_SECONDS) as client:
            resp = await client.post(
                f"{base_url}/api/generate",
                json={
                    "model": model_to_use,
                    "prompt": f"{system_prompt}\n\n{user_prompt}",
                    "stream": False,
                    "options": {
                        "temperature": 0.2,  # Low temperature for factual consistency
                        "num_predict": 300
                    }
                }
            )
            if resp.status_code == 200:
                result_json = resp.json()
                ai_text = result_json.get("response", "").strip()
                if ai_text:
                    return ai_text, True, model_to_use
    except Exception as e:
        print(f"[!] Ollama request failed or timed out: {e}")

    # Fallback if generation failed
    fallback_text = (
        "[AI Engine: Response timed out. Displaying deterministic security analysis]\n\n" +
        generate_deterministic_explanation(
            scan_type, target, verdict, risk_level, risk_score, indicators, unverified_checks
        )
    )
    return fallback_text, False, None
