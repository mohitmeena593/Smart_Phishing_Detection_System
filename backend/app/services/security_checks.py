import socket
import ssl
from datetime import datetime, timezone
from typing import Dict, Any, List, Tuple, Optional
from urllib.parse import urlparse
import httpx
from backend.app.core.security import validate_url, resolve_hostname_safely, is_prohibited_ip, is_ip_address
from backend.app.core.config import settings


async def perform_security_checks(
    url: str,
    allow_private: bool = False,
    timeout: float = 3.5
) -> Tuple[Dict[str, Any], List[Dict[str, str]], List[str]]:
    """
    Perform deterministic Layer 2 security inspections:
    - SSRF safe DNS resolution
    - SSL/TLS certificate inspection
    - Hop-by-hop redirect verification with SSRF validation
    - Domain age heuristics
    Returns: (results_dict, indicators_list, unverified_checks)
    """
    indicators: List[Dict[str, str]] = []
    unverified: List[str] = []
    
    parsed = urlparse(url if "://" in url else "http://" + url)
    hostname = (parsed.hostname or "").lower()
    scheme = (parsed.scheme or "http").lower()
    port = parsed.port or (443 if scheme == "https" else 80)

    # 1. DNS Resolution & SSRF Protection
    dns_success, resolved_ips, dns_err = resolve_hostname_safely(
        hostname, timeout=settings.DNS_TIMEOUT_SECONDS, allow_private=allow_private
    )
    
    dns_data: Dict[str, Any] = {
        "hostname": hostname,
        "resolved_ips": resolved_ips,
        "dns_verified": dns_success,
        "error": dns_err
    }

    if not dns_success:
        if "prohibited" in (dns_err or "").lower() or "ssrf" in (dns_err or "").lower():
            indicators.append({
                "category": "Layer 2: Network Safety",
                "severity": "critical",
                "name": "SSRF Prohibited Destination Blocked",
                "description": f"Domain resolved to private or internal infrastructure: {dns_err}",
                "evidence": str(resolved_ips)
            })
            # Cease further remote connection attempts
            return {"dns": dns_data, "tls": {}, "redirects": []}, indicators, unverified
        else:
            unverified.append("DNS Resolution (Domain could not be resolved; host may be inactive or non-existent)")

    # 2. TLS/SSL Certificate Inspection
    # For HTTP URLs, TLS is not applicable — do not mark as "valid: False" (which implies failure).
    tls_data: Dict[str, Any] = {
        "https": scheme == "https",
        "valid": False,
        "not_applicable": scheme != "https",  # True when TLS check is irrelevant to this URL
    }
    if scheme == "https" and dns_success and not is_ip_address(hostname):
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((hostname, port), timeout=timeout) as sock:
                with ctx.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()
                    if cert:
                        not_after_str = cert.get("notAfter")
                        issuer_info = dict(x[0] for x in cert.get("issuer", []))
                        subject_info = dict(x[0] for x in cert.get("subject", []))
                        
                        tls_data.update({
                            "valid": True,
                            "issuer": issuer_info.get("organizationName", issuer_info.get("commonName", "Unknown")),
                            "subject": subject_info.get("commonName", hostname),
                            "expires": not_after_str
                        })

                        # Check certificate expiration
                        if not_after_str:
                            exp_date = datetime.strptime(not_after_str, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
                            days_remaining = (exp_date - datetime.now(timezone.utc)).days
                            if days_remaining < 0:
                                indicators.append({
                                    "category": "Layer 2: TLS/SSL",
                                    "severity": "high",
                                    "name": "Expired SSL/TLS Certificate",
                                    "description": f"The HTTPS certificate expired on {not_after_str}.",
                                    "evidence": not_after_str
                                })
        except ssl.SSLCertVerificationError as e:
            tls_data["error"] = f"SSL Verification Failed: {e.verify_message}"
            indicators.append({
                "category": "Layer 2: TLS/SSL",
                "severity": "high",
                "name": "Invalid or Untrusted TLS Certificate",
                "description": f"SSL verification failed: {e.verify_message}. The site certificate is untrusted, self-signed, or mismatched.",
                "evidence": e.verify_message
            })
        except Exception as e:
            tls_data["error"] = f"TLS handshake could not be completed: {str(e)}"
            unverified.append(f"TLS Inspection ({str(e)})")
    elif scheme != "https":
        unverified.append("TLS Certificate (Target does not use HTTPS)")

    # 3. Hop-by-Hop Redirect Tracer with Per-Hop SSRF Checking
    redirect_chain: List[Dict[str, Any]] = []
    final_url = url
    if dns_success:
        current_url = url if "://" in url else "http://" + url
        try:
            async with httpx.AsyncClient(
                follow_redirects=False,
                verify=True,
                timeout=httpx.Timeout(timeout, connect=2.0)
            ) as client:
                for hop in range(settings.MAX_REDIRECTS):
                    # Validate URL and resolve IP before each hop
                    valid, err, comp = validate_url(current_url, allow_private=allow_private)
                    if not valid:
                        indicators.append({
                            "category": "Layer 2: Redirect Safety",
                            "severity": "high",
                            "name": "Dangerous Redirect Target",
                            "description": f"Redirect chain hopped to an unsafe URL: {err}",
                            "evidence": current_url
                        })
                        break

                    hop_host = comp["hostname"]
                    h_ok, h_ips, h_err = resolve_hostname_safely(hop_host, timeout=2.0, allow_private=allow_private)
                    if not h_ok:
                        indicators.append({
                            "category": "Layer 2: Redirect Safety",
                            "severity": "high",
                            "name": "Redirect to Prohibited Destination",
                            "description": f"Redirect hop '{hop_host}' blocked: {h_err}",
                            "evidence": hop_host
                        })
                        break

                    try:
                        resp = await client.head(current_url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) PhishDetect/1.0"})
                        if resp.status_code in (301, 302, 303, 307, 308) and "location" in resp.headers:
                            next_url = resp.headers["location"]
                            if not next_url.startswith("http"):
                                # Relative redirect
                                from urllib.parse import urljoin
                                next_url = urljoin(current_url, next_url)
                            redirect_chain.append({
                                "hop": hop + 1,
                                "from": current_url,
                                "to": next_url,
                                "status": resp.status_code
                            })
                            current_url = next_url
                        else:
                            final_url = current_url
                            break
                    except httpx.ConnectError as conn_err:
                        # httpx wraps ssl.SSLError inside ConnectError for TLS failures.
                        # Distinguish TLS verification failures from plain connection errors.
                        cause = conn_err.__cause__
                        if isinstance(cause, ssl.SSLError):
                            indicators.append({
                                "category": "Layer 2: Redirect Safety",
                                "severity": "high",
                                "name": "Invalid TLS Certificate on Redirect Target",
                                "description": (
                                    f"Redirect hop '{current_url}' failed TLS verification "
                                    f"({cause.reason if hasattr(cause, 'reason') else str(cause)}). "
                                    "Self-signed or invalid certificates on redirect targets are a strong phishing signal."
                                ),
                                "evidence": str(cause)
                            })
                        else:
                            # Network connectivity issue — not a confirmed indicator
                            unverified.append(f"Redirect hop unreachable: {conn_err}")
                        final_url = current_url
                        break
                    except Exception:
                        final_url = current_url
                        break
        except Exception as e:
            unverified.append(f"Redirect Trace ({str(e)})")

        if len(redirect_chain) >= 3:
            indicators.append({
                "category": "Layer 2: Network",
                "severity": "medium",
                "name": "Excessive Redirect Chain",
                "description": f"URL redirects through {len(redirect_chain)} hops, often used in phishing to bypass automated scanners.",
                "evidence": f"{len(redirect_chain)} hops"
            })

    # 4. Domain Age Estimation via RDAP (with safe timeout and graceful fallback)
    domain_age_days: Optional[int] = None
    if dns_success and not is_ip_address(hostname):
        parts = hostname.split(".")
        if len(parts) >= 2:
            apex_domain = ".".join(parts[-2:])
            try:
                async with httpx.AsyncClient(timeout=2.0) as client:
                    rdap_url = f"https://rdap.org/domain/{apex_domain}"
                    rdap_resp = await client.get(rdap_url)
                    if rdap_resp.status_code == 200:
                        rdap_json = rdap_resp.json()
                        events = rdap_json.get("events", [])
                        for ev in events:
                            if ev.get("eventAction") in ("registration", "created"):
                                reg_date_str = ev.get("eventDate")
                                if reg_date_str:
                                    reg_date = datetime.fromisoformat(reg_date_str.replace("Z", "+00:00"))
                                    domain_age_days = (datetime.now(timezone.utc) - reg_date).days
                                    break
            except Exception:
                unverified.append("Domain Registration Age (RDAP query timed out or unavailable)")

        if domain_age_days is not None:
            if domain_age_days < 30:
                indicators.append({
                    "category": "Layer 2: Domain Age",
                    "severity": "high",
                    "name": f"Newly Registered Domain ({domain_age_days} days old)",
                    "description": f"Domain was registered only {domain_age_days} days ago. Newly created domains have an extremely high statistical correlation with malicious phishing campaigns.",
                    "evidence": f"{domain_age_days} days"
                })
        else:
            if "Domain Registration Age (RDAP query timed out or unavailable)" not in unverified:
                unverified.append("Domain Registration Age (Reliable RDAP data not available for this TLD)")

    results: Dict[str, Any] = {
        "dns": dns_data,
        "tls": tls_data,
        "redirect_chain": redirect_chain,
        "final_url": final_url,
        "domain_age_days": domain_age_days
    }
    return results, indicators, unverified
