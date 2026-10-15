import math
import re
from typing import Dict, Any, List, Tuple
from urllib.parse import urlparse
from backend.app.core.security import is_ip_address

# Suspicious high-risk TLDs often abused in automated phishing campaigns
SUSPICIOUS_TLDS = {
    "tk", "ml", "ga", "cf", "gq", "top", "xyz", "buzz", "work", "loan", 
    "click", "fit", "surf", "rest", "party", "gdn", "date", "racing",
    "wang", "bid", "kim", "country", "stream", "download", "men"
}

# Major brands frequently impersonated in phishing attacks
TARGET_BRANDS = [
    "paypal", "apple", "microsoft", "google", "amazon", "netflix",
    "facebook", "instagram", "whatsapp", "chase", "wellsfargo", "bankofamerica",
    "citi", "binance", "coinbase", "metamask", "steam", "adobe", "dropbox",
    "linkedin", "twitter", "outlook", "office365", "icloud"
]

# Sensitive phishing action keywords
SENSITIVE_KEYWORDS = [
    "login", "signin", "verify", "verification", "secure", "security",
    "update", "account", "banking", "authenticate", "confirm", "password",
    "credential", "suspend", "suspended", "wallet", "recovery", "validation"
]


def calculate_shannon_entropy(text: str) -> float:
    """Calculate Shannon entropy of a string to detect randomized/generated strings."""
    if not text:
        return 0.0
    entropy = 0.0
    text_len = len(text)
    freq: Dict[str, int] = {}
    for char in text:
        freq[char] = freq.get(char, 0) + 1
    for count in freq.values():
        p = count / text_len
        entropy -= p * math.log2(p)
    return round(entropy, 4)


def extract_url_features(url: str) -> Tuple[Dict[str, Any], List[Dict[str, str]]]:
    """
    Extract lexical, structural, and semantic features from a URL.
    Returns: (features_dict, indicators_list)
    """
    indicators: List[Dict[str, str]] = []
    
    # Ensure scheme for standard parsing
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        parsed = urlparse("http://" + url)
    else:
        parsed = urlparse(url)

    scheme = (parsed.scheme or "http").lower()
    netloc = (parsed.netloc or "").lower()
    hostname = (parsed.hostname or "").lower()
    path = parsed.path or ""
    query = parsed.query or ""

    url_length = len(url)
    hostname_length = len(hostname)
    path_length = len(path)
    query_length = len(query)

    num_dots = url.count(".")
    num_hyphens = url.count("-")
    num_underscores = url.count("_")
    num_slashes = url.count("/")
    num_question_marks = url.count("?")
    num_equals = url.count("=")
    num_at = url.count("@")
    num_ampersands = url.count("&")
    num_percent = url.count("%")
    num_digits = sum(1 for c in url if c.isdigit())
    digit_ratio = round(num_digits / max(url_length, 1), 4)

    # 1. IP address in hostname
    is_ip = is_ip_address(hostname)
    if is_ip:
        indicators.append({
            "category": "Layer 1: Structural",
            "severity": "high",
            "name": "Direct IP Hostname",
            "description": f"The URL uses a direct IP address ({hostname}) instead of a registered domain name, common in phishing and malware command-and-control.",
            "evidence": hostname
        })

    # 2. Punycode / IDN Homograph attack check
    is_punycode = hostname.startswith("xn--") or ".xn--" in hostname
    non_ascii = any(ord(c) > 127 for c in hostname)
    if is_punycode or non_ascii:
        indicators.append({
            "category": "Layer 1: Homoglyph",
            "severity": "high",
            "name": "Punycode / IDN Homograph Deception",
            "description": "The domain uses internationalized encoding (Punycode) or non-ASCII characters, which is frequently used to impersonate legitimate domains visually.",
            "evidence": hostname
        })

    # 3. Subdomain analysis
    domain_parts = hostname.split(".")
    subdomain_count = max(0, len(domain_parts) - 2) if not is_ip else 0
    tld = domain_parts[-1] if len(domain_parts) > 1 else ""
    if subdomain_count >= 3:
        indicators.append({
            "category": "Layer 1: Lexical",
            "severity": "medium",
            "name": "Excessive Subdomains",
            "description": f"URL hostname has {subdomain_count} nested subdomains, which is common in phishing attacks attempting to bury the true destination.",
            "evidence": hostname
        })

    # 4. Suspicious TLD check
    has_suspicious_tld = tld in SUSPICIOUS_TLDS
    if has_suspicious_tld:
        indicators.append({
            "category": "Layer 1: Domain Reputation",
            "severity": "medium",
            "name": f"High-Risk Top Level Domain (.{tld})",
            "description": f"The TLD '.{tld}' is frequently associated with free registration, spam, and phishing campaigns.",
            "evidence": f".{tld}"
        })

    # 5. At-symbol check
    has_at_symbol = "@" in url
    if has_at_symbol:
        indicators.append({
            "category": "Layer 1: Obfuscation",
            "severity": "high",
            "name": "URL Obfuscation with '@' Symbol",
            "description": "Browsers treat content before '@' as user credentials and route to the host after '@', deceiving users regarding destination.",
            "evidence": url
        })

    # 6. Brand Impersonation in subdomains/paths
    impersonated_brand = None
    # Main domain without subdomains (e.g. `paypal.com` or `evil-paypal.com`)
    main_domain = ".".join(domain_parts[-2:]) if len(domain_parts) >= 2 else hostname
    for brand in TARGET_BRANDS:
        # If brand name is present in hostname or path, but domain is NOT the official domain
        if brand in hostname:
            if not (hostname == f"{brand}.com" or hostname.endswith(f".{brand}.com")):
                impersonated_brand = brand
                indicators.append({
                    "category": "Layer 1: Brand Impersonation",
                    "severity": "high",
                    "name": f"Potential Impersonation of '{brand.capitalize()}'",
                    "description": f"The brand name '{brand}' appears in the hostname ('{hostname}'), but the root domain does not belong to the official service.",
                    "evidence": hostname
                })
                break
        elif brand in path:
            # Sensitive keyword also in path or hostname
            if any(kw in path or kw in hostname for kw in SENSITIVE_KEYWORDS):
                impersonated_brand = brand
                indicators.append({
                    "category": "Layer 1: Brand Impersonation",
                    "severity": "medium",
                    "name": f"Brand Target Mentioned with Credential Keywords",
                    "description": f"The path mentions '{brand}' alongside authentication/security keywords.",
                    "evidence": path
                })
                break

    # 7. Sensitive Action Keywords
    matched_keywords = [kw for kw in SENSITIVE_KEYWORDS if kw in path or kw in query]
    if len(matched_keywords) >= 2:
        indicators.append({
            "category": "Layer 1: Social Engineering",
            "severity": "medium",
            "name": "Credential Harvesting Keywords Detected",
            "description": f"URL path/query contains urgent authentication keywords: {', '.join(matched_keywords)}.",
            "evidence": ", ".join(matched_keywords)
        })

    # 8. Entropy calculation
    entropy = calculate_shannon_entropy(hostname)
    if entropy > 4.2 and not is_ip:
        indicators.append({
            "category": "Layer 1: Complexity",
            "severity": "low",
            "name": "High Character Entropy",
            "description": f"Hostname entropy ({entropy:.2f}) indicates potential algorithmically generated domain (DGA) or random string obfuscation.",
            "evidence": str(entropy)
        })

    # 9. HTTPS check
    is_https = 1 if scheme == "https" else 0
    if not is_https:
        indicators.append({
            "category": "Layer 1: Protocol Security",
            "severity": "low",
            "name": "Unencrypted HTTP Scheme",
            "description": "URL uses plaintext HTTP instead of secure HTTPS. Modern legitimate banking and authentication portals mandate HTTPS.",
            "evidence": scheme
        })

    # 10. Port anomaly
    port = parsed.port
    has_port_anomaly = False
    if port and port not in (80, 443):
        has_port_anomaly = True
        indicators.append({
            "category": "Layer 1: Network",
            "severity": "medium",
            "name": f"Non-Standard Port ({port})",
            "description": f"Web traffic is routed over non-standard port {port}.",
            "evidence": str(port)
        })

    # 11. Extreme length
    if url_length > 120:
        indicators.append({
            "category": "Layer 1: Structure",
            "severity": "low",
            "name": "Excessive URL Length",
            "description": f"URL length is {url_length} characters, commonly used to hide malicious parameters or overflow address bars.",
            "evidence": f"{url_length} chars"
        })

    features: Dict[str, Any] = {
        "url_length": url_length,
        "domain_length": hostname_length,
        "path_length": path_length,
        "query_length": query_length,
        "num_dots": num_dots,
        "num_hyphens": num_hyphens,
        "num_underscores": num_underscores,
        "num_slashes": num_slashes,
        "num_question_marks": num_question_marks,
        "num_equals": num_equals,
        "num_at": num_at,
        "num_ampersands": num_ampersands,
        "num_percent": num_percent,
        "num_digits": num_digits,
        "digit_ratio": digit_ratio,
        "is_ip_domain": 1 if is_ip else 0,
        "is_punycode": 1 if is_punycode else 0,
        "subdomain_count": subdomain_count,
        "shannon_entropy": entropy,
        "is_https": is_https,
        "has_suspicious_tld": 1 if has_suspicious_tld else 0,
        "has_brand_impersonation": 1 if impersonated_brand else 0,
        "has_port_anomaly": 1 if has_port_anomaly else 0,
        "has_at_symbol": 1 if has_at_symbol else 0,
        "sensitive_keyword_count": len(matched_keywords)
    }

    return features, indicators
