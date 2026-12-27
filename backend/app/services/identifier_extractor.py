"""
Identifier Extraction Service
==============================
Extracts structured identifiers from free-form text (messages, emails, URL content).

Supported types:
  - Indian mobile phone numbers
  - Email addresses
  - UPI ID / VPA candidates
  - PAN identifiers
  - Aadhaar number candidates
  - URLs
  - Domain names

Design rules:
  - Extraction is format-based only. A matching format does NOT imply the identifier
    belongs to a real person, organisation, or is involved in phishing.
  - Extracted identifiers MUST NOT directly raise phishing risk scores.
  - Sensitive identifiers (Aadhaar, PAN) are masked before returning.
  - No sensitive identifier is logged.
  - Duplicates are removed based on the normalised value.
  - Handles empty, malformed, and large input safely.
"""

import re
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants & Patterns
# ---------------------------------------------------------------------------

# Indian mobile: 10-digit starting with 6-9, optionally prefixed +91 or 0
# We require exactly 10 digits after stripping the country code / leading 0
# to avoid treating bank account numbers or zip codes as phone numbers.
_PHONE_PREFIX = r"(?:(?:\+91|0091|91)\s*[-.\s]?)?"
_PHONE_BODY = r"[6-9]\d{9}"
_PHONE_PATTERN = re.compile(
    rf"(?<!\d){_PHONE_PREFIX}({_PHONE_BODY})(?!\d)",
    re.ASCII,
)

# Email address
_EMAIL_PATTERN = re.compile(
    r"\b[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}\b",
    re.ASCII | re.IGNORECASE,
)

# UPI / VPA: <localpart>@<psp-handle>
# Common PSP handles: upi, paytm, oksbi, okicici, okhdfcbank, ybl, ibl, etc.
# A UPI ID is structurally an email address, but the domain is a PSP handle,
# not a standard internet domain.
# We separate UPI from generic email by requiring the domain to be a known
# PSP handle or end with 'upi' / 'pay' / 'bank' / 'ybl' / 'ibl' etc.
_UPI_KNOWN_HANDLES = re.compile(
    r"\b[a-zA-Z0-9.\-_+]+@(?:paytm|oksbi|okicici|okhdfcbank|okaxis|ybl|ibl|apl|"
    r"upi|sbi|hdfcbank|icici|axisbank|kotak|indus|rbl|dbs|federal|pnb|boi|bob|"
    r"union|canara|syndicate|airtel|jiomoney|phonepe|gpay|amazonpay|nsdl|mahb|"
    r"aubank|equitas|saraswat|tjsb|zoho|yapl|postbank|finab|pingpay|timecosmos|"
    r"freecharge|mobikwik|abfspay|hsbc|citi|sc|deutsche|idbi|idfcbank|"
    r"esselrail|cnrb|apnapaisa|jupiter|slice|muvin|anq|yesbank|lvb|dcb|"
    r"nkgsb|karurvysya|tmbbank|kvb|denabank|vijayabank|idfc|bandhan|"
    r"corporation|laxmib|psb|syndicatebank|andbbank|allbank|ubi)\b",
    re.IGNORECASE,
)
# Catch-all: any @<word> handle that looks like UPI (not a registered internet TLD)
_UPI_GENERIC = re.compile(
    r"\b[a-zA-Z0-9.\-_+]{3,}@[a-zA-Z]{3,10}\b",
    re.IGNORECASE,
)
# Standard internet TLDs — these are email, not UPI
_INTERNET_TLDS = {
    "com", "org", "net", "edu", "gov", "io", "in", "co",
    "info", "biz", "me", "app", "dev", "ai", "uk", "us",
}

# PAN: 5 uppercase letters + 4 digits + 1 uppercase letter
# Format: AAAAA9999A (Indian permanent account number)
_PAN_PATTERN = re.compile(
    r"\b([A-Z]{5}[0-9]{4}[A-Z])\b",
    re.ASCII,
)

# Aadhaar: 12-digit number. Must NOT be part of a longer digit sequence.
# Common formats: 1234 5678 9012 or 1234-5678-9012 or 123456789012
# We use strict word-boundary approach and reject sequences embedded in longer numbers.
_AADHAAR_PATTERN = re.compile(
    r"(?<!\d)(\d{4}[\s\-]?\d{4}[\s\-]?\d{4})(?!\d)"
)

# URLs
_URL_PATTERN = re.compile(
    r"(?:https?://|www\.)[^\s<>\"'{}|\\^`\[\]]{3,}",
    re.IGNORECASE,
)

# Domain names (standalone, not part of an email or URL already captured)
_DOMAIN_PATTERN = re.compile(
    r"(?<![/@])(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)"
    r"+(?:com|org|net|edu|gov|in|io|co|info|biz|me|app|dev|ai|uk|us|xyz|"
    r"online|site|web|store|tech|click|link|top|live|tk|ml|ga|cf|pw|gq|"
    r"buzz|club|review|work|party|win|loan|date|stream|download)\b",
    re.IGNORECASE,
)

# Input safety limits
_MAX_INPUT_LENGTH = 100_000  # characters


# ---------------------------------------------------------------------------
# Masking helpers
# ---------------------------------------------------------------------------

def _mask_aadhaar(raw: str) -> str:
    """Mask first 8 digits: XXXX XXXX 9012."""
    digits = re.sub(r"[\s\-]", "", raw)
    if len(digits) == 12:
        return f"XXXX XXXX {digits[-4:]}"
    return "XXXX XXXX XXXX"


def _mask_pan(raw: str) -> str:
    """Mask middle 4 digits: AAAXX9999A → AAAXXXXXXА."""
    if len(raw) == 10:
        return raw[:3] + "XXXXXXX"
    return "XXXXXXXXXX"


def _mask_phone(raw: str) -> str:
    """Mask middle 5 digits: 98765XXXXX."""
    digits = re.sub(r"[\s\-.()+]", "", raw)[-10:]  # keep last 10 digits
    if len(digits) == 10:
        return digits[:2] + "XXXXX" + digits[-3:]
    return "XXXXXXXXXX"


def _mask_email(raw: str) -> str:
    """Mask local part beyond first 2 chars: ab***@domain.com.
    If local part is 1 char: a***@domain.com.
    """
    if "@" in raw:
        local, domain = raw.rsplit("@", 1)
        if len(local) >= 2:
            return local[:2] + "***@" + domain
        return local[:1] + "***@" + domain
    return raw[:2] + "***"


# ---------------------------------------------------------------------------
# Individual extractors
# ---------------------------------------------------------------------------

def _extract_phones(text: str) -> List[Dict[str, Any]]:
    results = []
    seen = set()
    for m in _PHONE_PATTERN.finditer(text):
        digits = re.sub(r"[\s\-.()+]", "", m.group(0))
        # Normalise to last 10 digits (strip country code)
        phone_10 = digits[-10:]
        if phone_10 in seen:
            continue
        seen.add(phone_10)
        results.append({
            "type": "indian_mobile",
            "masked_value": _mask_phone(phone_10),
            "confidence": "high",
            "validation_status": "format_valid",
            "source_location": f"char:{m.start()}",
        })
    return results


def _extract_emails(text: str) -> List[Dict[str, Any]]:
    results = []
    seen = set()
    for m in _EMAIL_PATTERN.finditer(text):
        raw = m.group(0).lower()
        if raw in seen:
            continue
        seen.add(raw)
        results.append({
            "type": "email_address",
            "masked_value": _mask_email(raw),
            "confidence": "high",
            "validation_status": "format_valid",
            "source_location": f"char:{m.start()}",
        })
    return results


def _extract_upi(text: str) -> List[Dict[str, Any]]:
    """
    Extract UPI VPA candidates.

    Strategy:
    1. First match against known PSP handles — high confidence.
    2. Then match generic @<word> patterns that are NOT standard internet TLDs — medium confidence.
    Email addresses on standard TLDs are explicitly excluded.
    """
    results = []
    seen = set()

    # High-confidence: known PSP handle
    for m in _UPI_KNOWN_HANDLES.finditer(text):
        raw = m.group(0).lower()
        if raw in seen:
            continue
        seen.add(raw)
        results.append({
            "type": "upi_vpa",
            "masked_value": _mask_email(raw),  # UPI IDs treated like emails for masking
            "confidence": "high",
            "validation_status": "known_psp_handle",
            "source_location": f"char:{m.start()}",
        })

    # Medium-confidence: generic @<word> not an internet TLD
    # First, build a set of all full email addresses in the text so we can exclude them.
    _known_emails = {m2.group(0).lower() for m2 in _EMAIL_PATTERN.finditer(text)}

    for m in _UPI_GENERIC.finditer(text):
        raw = m.group(0).lower()
        if raw in seen:
            continue
        # Extract the handle part (after @)
        handle = raw.split("@")[-1]
        if handle in _INTERNET_TLDS or "." in handle:
            # It's a regular email address domain — skip
            continue
        # Check if the match is part of a full email address (e.g. sender@gmail is part
        # of sender@gmail.com). The regex stops at the word boundary before ".com", so
        # the matched text does NOT include the TLD — but the original text does.
        # We detect this by checking whether the character immediately after the match
        # is a dot (indicating a domain extension follows).
        end_pos = m.end()
        if end_pos < len(text) and text[end_pos] == ".":
            continue  # e.g. sender@gmail.com — the dot after "gmail" tells us it's an email
        # Also skip if the raw match itself is a prefix of any known email
        if any(raw == email.rsplit("@", 1)[0] + "@" + email.rsplit("@", 1)[1].split(".")[0]
               for email in _known_emails):
            continue
        seen.add(raw)
        results.append({
            "type": "upi_vpa",
            "masked_value": _mask_email(raw),
            "confidence": "medium",
            "validation_status": "unrecognised_psp_handle",
            "source_location": f"char:{m.start()}",
        })

    return results


def _extract_pan(text: str) -> List[Dict[str, Any]]:
    results = []
    seen = set()
    for m in _PAN_PATTERN.finditer(text):
        raw = m.group(1)
        if raw in seen:
            continue
        seen.add(raw)
        # Basic structural validation: 4th char indicates entity type
        entity_char = raw[3]
        entity_map = {
            "P": "Individual",
            "C": "Company",
            "H": "HUF",
            "F": "Firm/LLP",
            "A": "AOP/BOI",
            "T": "Trust",
            "G": "Government",
        }
        entity = entity_map.get(entity_char, "Unknown")
        results.append({
            "type": "pan",
            "masked_value": _mask_pan(raw),
            "confidence": "high",
            "validation_status": f"format_valid (entity: {entity})",
            "source_location": f"char:{m.start()}",
        })
    return results


def _extract_aadhaar(text: str) -> List[Dict[str, Any]]:
    results = []
    seen = set()
    for m in _AADHAAR_PATTERN.finditer(text):
        raw = m.group(1)
        digits = re.sub(r"[\s\-]", "", raw)
        if digits in seen:
            continue
        # Reject sequences that are obviously not Aadhaar (all same digit, all zeros, etc.)
        if len(set(digits)) < 3:
            continue
        # Reject if it starts with 0 or 1 (Aadhaar does not start with 0 or 1)
        if digits[0] in ("0", "1"):
            continue
        seen.add(digits)
        results.append({
            "type": "aadhaar",
            "masked_value": _mask_aadhaar(raw),
            "confidence": "medium",
            "validation_status": "format_candidate",
            "source_location": f"char:{m.start()}",
        })
    return results


def _extract_urls(text: str) -> List[Dict[str, Any]]:
    results = []
    seen = set()
    for m in _URL_PATTERN.finditer(text):
        raw = m.group(0).rstrip(".,;:!?)")  # strip trailing punctuation
        if raw.lower() in seen:
            continue
        seen.add(raw.lower())
        results.append({
            "type": "url",
            "masked_value": raw,  # URLs are not masked — they are the evidence
            "confidence": "high",
            "validation_status": "format_valid",
            "source_location": f"char:{m.start()}",
        })
    return results


def _extract_domains(text: str, already_in_urls: set) -> List[Dict[str, Any]]:
    results = []
    seen = set()
    for m in _DOMAIN_PATTERN.finditer(text):
        raw = m.group(0).lower()
        if raw in seen:
            continue
        # Skip if this domain is already part of a captured URL
        if any(raw in u for u in already_in_urls):
            continue
        # Skip if it's the domain part of an email (preceded by @)
        start = m.start()
        if start > 0 and text[start - 1] == "@":
            continue
        seen.add(raw)
        results.append({
            "type": "domain",
            "masked_value": raw,
            "confidence": "medium",
            "validation_status": "format_valid",
            "source_location": f"char:{start}",
        })
    return results


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def extract_identifiers(text: str, source_label: str = "text") -> List[Dict[str, Any]]:
    """
    Extract all supported identifier types from `text`.

    Returns a list of ExtractedIdentifier dicts. No sensitive value is ever
    returned in plaintext — Aadhaar, PAN, and phone numbers are masked.

    Args:
        text: The input text to scan.
        source_label: Human-readable label for where this text came from
                      (e.g. 'email_body', 'message_content').

    Returns:
        List of dicts with keys: type, masked_value, confidence,
        validation_status, source_location.
    """
    if not text or not isinstance(text, str):
        return []

    # Safety: truncate excessively long inputs
    if len(text) > _MAX_INPUT_LENGTH:
        text = text[:_MAX_INPUT_LENGTH]

    results: List[Dict[str, Any]] = []

    urls = _extract_urls(text)
    results.extend(urls)
    url_values = {u["masked_value"].lower() for u in urls}

    results.extend(_extract_domains(text, url_values))
    results.extend(_extract_upi(text))   # before email — UPI looks like email
    results.extend(_extract_emails(text))
    results.extend(_extract_phones(text))
    results.extend(_extract_pan(text))
    results.extend(_extract_aadhaar(text))

    # Annotate source
    for item in results:
        item["source_location"] = f"{source_label}:{item['source_location']}"

    return results


def mask_for_history(identifiers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Return a copy of the identifier list safe for database storage.
    All values are already masked at extraction time — this is a passthrough
    that explicitly documents the invariant.
    """
    return [dict(i) for i in identifiers]
