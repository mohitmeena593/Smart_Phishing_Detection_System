import math
import re
from typing import Dict, Any, List
from urllib.parse import urlparse

FEATURE_NAMES = [
    "url_length",
    "domain_length",
    "path_length",
    "query_length",
    "num_dots",
    "num_hyphens",
    "num_underscores",
    "num_slashes",
    "num_question_marks",
    "num_equals",
    "num_at",
    "num_ampersands",
    "num_percent",
    "num_digits",
    "digit_ratio",
    "is_ip_domain",
    "is_punycode",
    "subdomain_count",
    "shannon_entropy",
    "is_https",
    "has_suspicious_tld",
    "has_brand_impersonation",
    "has_port_anomaly",
    "has_at_symbol",
    "sensitive_keyword_count"
]

SUSPICIOUS_TLDS = {
    "tk", "ml", "ga", "cf", "gq", "top", "xyz", "buzz", "work", "loan", 
    "click", "fit", "surf", "rest", "party", "gdn", "date", "racing",
    "wang", "bid", "kim", "country", "stream", "download", "men"
}

TARGET_BRANDS = [
    "paypal", "apple", "microsoft", "google", "amazon", "netflix",
    "facebook", "instagram", "whatsapp", "chase", "wellsfargo", "bankofamerica",
    "citi", "binance", "coinbase", "metamask", "steam", "adobe", "dropbox",
    "linkedin", "twitter", "outlook", "office365", "icloud"
]

SENSITIVE_KEYWORDS = [
    "login", "signin", "verify", "verification", "secure", "security",
    "update", "account", "banking", "authenticate", "confirm", "password",
    "credential", "suspend", "suspended", "wallet", "recovery", "validation"
]

IPV4_PATTERN = re.compile(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$")


def is_ip_host(host: str) -> bool:
    clean = host.strip("[]")
    if IPV4_PATTERN.match(clean):
        parts = clean.split(".")
        return all(0 <= int(p) <= 255 for p in parts)
    return ":" in clean


def calculate_entropy(text: str) -> float:
    if not text:
        return 0.0
    freq: Dict[str, int] = {}
    for c in text:
        freq[c] = freq.get(c, 0) + 1
    t_len = len(text)
    entropy = 0.0
    for cnt in freq.values():
        p = cnt / t_len
        entropy -= p * math.log2(p)
    return round(entropy, 4)


def extract_vector(url: str) -> List[float]:
    """Extract numeric feature vector strictly matching FEATURE_NAMES order."""
    if not isinstance(url, str) or not url.strip():
        return [0.0] * len(FEATURE_NAMES)

    clean_url = url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", clean_url):
        clean_url = "http://" + clean_url

    try:
        parsed = urlparse(clean_url)
    except Exception:
        return [0.0] * len(FEATURE_NAMES)

    scheme = (parsed.scheme or "http").lower()
    hostname = (parsed.hostname or "").lower()
    path = parsed.path or ""
    query = parsed.query or ""

    url_length = len(clean_url)
    domain_length = len(hostname)
    path_length = len(path)
    query_length = len(query)

    num_dots = clean_url.count(".")
    num_hyphens = clean_url.count("-")
    num_underscores = clean_url.count("_")
    num_slashes = clean_url.count("/")
    num_question_marks = clean_url.count("?")
    num_equals = clean_url.count("=")
    num_at = clean_url.count("@")
    num_ampersands = clean_url.count("&")
    num_percent = clean_url.count("%")
    num_digits = sum(1 for c in clean_url if c.isdigit())
    digit_ratio = round(num_digits / max(url_length, 1), 4)

    is_ip = 1.0 if is_ip_host(hostname) else 0.0
    is_punycode = 1.0 if (hostname.startswith("xn--") or ".xn--" in hostname or any(ord(c) > 127 for c in hostname)) else 0.0

    domain_parts = hostname.split(".")
    subdomain_count = float(max(0, len(domain_parts) - 2)) if is_ip == 0.0 else 0.0
    tld = domain_parts[-1] if len(domain_parts) > 1 else ""

    entropy = calculate_entropy(hostname)
    is_https = 1.0 if scheme == "https" else 0.0
    has_suspicious_tld = 1.0 if tld in SUSPICIOUS_TLDS else 0.0

    has_brand = 0.0
    for brand in TARGET_BRANDS:
        if brand in hostname:
            if not (hostname == f"{brand}.com" or hostname.endswith(f".{brand}.com")):
                has_brand = 1.0
                break
        elif brand in path and any(kw in path for kw in SENSITIVE_KEYWORDS):
            has_brand = 1.0
            break

    port = parsed.port
    has_port_anomaly = 1.0 if (port and port not in (80, 443)) else 0.0
    has_at_symbol = 1.0 if "@" in clean_url else 0.0
    sensitive_count = float(sum(1 for kw in SENSITIVE_KEYWORDS if kw in path or kw in query))

    return [
        float(url_length),
        float(domain_length),
        float(path_length),
        float(query_length),
        float(num_dots),
        float(num_hyphens),
        float(num_underscores),
        float(num_slashes),
        float(num_question_marks),
        float(num_equals),
        float(num_at),
        float(num_ampersands),
        float(num_percent),
        float(num_digits),
        float(digit_ratio),
        is_ip,
        is_punycode,
        subdomain_count,
        float(entropy),
        is_https,
        has_suspicious_tld,
        has_brand,
        has_port_anomaly,
        has_at_symbol,
        sensitive_count
    ]
