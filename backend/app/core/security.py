import ipaddress
import re
import socket
from typing import List, Tuple, Optional
from urllib.parse import urlparse

# Prohibited IPv4 / IPv6 Networks (SSRF Mitigation)
PROHIBITED_NETWORKS = [
    ipaddress.ip_network("0.0.0.0/8"),         # Current network (only valid as source)
    ipaddress.ip_network("10.0.0.0/8"),        # RFC 1918 Private
    ipaddress.ip_network("100.64.0.0/10"),     # Carrier grade NAT
    ipaddress.ip_network("127.0.0.0/8"),       # Loopback
    ipaddress.ip_network("169.254.0.0/16"),    # Link-local & Cloud Metadata (AWS, Azure, GCP)
    ipaddress.ip_network("172.16.0.0/12"),     # RFC 1918 Private
    ipaddress.ip_network("192.0.0.0/24"),      # IETF Protocol Assignments
    ipaddress.ip_network("192.0.2.0/24"),      # Documentation (TEST-NET-1)
    ipaddress.ip_network("192.168.0.0/16"),    # RFC 1918 Private
    ipaddress.ip_network("198.18.0.0/15"),     # Benchmarking
    ipaddress.ip_network("198.51.100.0/24"),   # Documentation (TEST-NET-2)
    ipaddress.ip_network("203.0.113.0/24"),    # Documentation (TEST-NET-3)
    ipaddress.ip_network("224.0.0.0/4"),       # Multicast
    ipaddress.ip_network("240.0.0.0/4"),       # Reserved for future use
    ipaddress.ip_network("255.255.255.255/32"),# Broadcast
    # IPv6 Prohibited
    ipaddress.ip_network("::1/128"),           # IPv6 Loopback
    ipaddress.ip_network("::/128"),            # Unspecified
    ipaddress.ip_network("fc00::/7"),          # Unique local (ULA)
    ipaddress.ip_network("fe80::/10"),         # Link-local unicast
    ipaddress.ip_network("ff00::/8"),          # Multicast
]

PROHIBITED_HOSTNAMES = {
    "localhost",
    "localhost.localdomain",
    "metadata.google.internal",
    "169.254.169.254",
    "instance-data",
}


def is_ip_address(host: str) -> bool:
    """Return True if host is an IPv4 or IPv6 address."""
    try:
        ipaddress.ip_address(host.strip("[]"))
        return True
    except ValueError:
        return False


def is_prohibited_ip(ip_str: str) -> bool:
    """
    Check if an IP address belongs to loopback, private, link-local,
    multicast, or cloud metadata ranges.
    """
    try:
        ip = ipaddress.ip_address(ip_str.strip("[]"))
        return any(ip in net for net in PROHIBITED_NETWORKS)
    except ValueError:
        return True  # If it cannot be parsed as a valid IP, fail closed


def validate_url(url: str, allow_private: bool = False) -> Tuple[bool, Optional[str], Optional[dict]]:
    """
    Strict URL validation for phishing scanning and SSRF protection.
    Returns: (is_valid, error_message, parsed_components)
    """
    if not url or not isinstance(url, str):
        return False, "URL cannot be empty.", None

    url = url.strip()
    if len(url) > 4096:
        return False, "URL length exceeds maximum allowed length of 4096 characters.", None

    # Auto-prefix http:// if user submitted domain without scheme
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "http://" + url

    try:
        parsed = urlparse(url)
    except Exception as e:
        return False, f"Malformed URL: {str(e)}", None

    scheme = (parsed.scheme or "").lower()
    if scheme not in ("http", "https"):
        return False, f"Unsupported scheme '{scheme}'. Only HTTP and HTTPS are permitted.", None

    host = (parsed.hostname or "").lower()
    if not host:
        return False, "URL must contain a valid hostname.", None

    # Check for embedded credentials (phishing vector & SSRF risk)
    if parsed.username or parsed.password:
        return False, "URLs with embedded credentials (user:pass@) are rejected for safety.", None

    # Check for prohibited hostnames
    if host in PROHIBITED_HOSTNAMES or host.endswith(".local") or host.endswith(".internal"):
        if not allow_private:
            return False, f"Destination hostname '{host}' resolves to prohibited local/internal infrastructure (SSRF blocked).", None

    # Check for direct IP address
    if is_ip_address(host):
        if not allow_private and is_prohibited_ip(host):
            return False, f"Destination IP '{host}' belongs to prohibited private/loopback/cloud-metadata space (SSRF blocked).", None

    # Port checking — parsed.port raises ValueError for non-integer port strings
    # (e.g. http://javascript:alert(1) parsed as host=javascript, port=alert(1))
    try:
        port = parsed.port
    except ValueError:
        return False, "URL contains a malformed or non-integer port value.", None
    if port is not None and port not in (80, 443, 8080, 8443):
        # We allow common web ports, but flag non-standard ones in feature extraction
        pass

    components = {
        "normalized_url": url,
        "scheme": scheme,
        "hostname": host,
        "port": port,
        "path": parsed.path or "/",
        "query": parsed.query or "",
        "fragment": parsed.fragment or "",
        "is_ip": is_ip_address(host)
    }
    return True, None, components


def resolve_hostname_safely(hostname: str, timeout: float = 3.0, allow_private: bool = False) -> Tuple[bool, List[str], Optional[str]]:
    """
    Resolve DNS for a hostname and verify that NONE of the resolved IPs
    are in prohibited private/loopback/cloud-metadata address spaces.
    Defends against DNS rebinding and SSRF.
    """
    if is_ip_address(hostname):
        if not allow_private and is_prohibited_ip(hostname):
            return False, [], f"Direct IP '{hostname}' is in prohibited IP address range."
        return True, [hostname], None

    resolved_ips: List[str] = []
    old_timeout = socket.getdefaulttimeout()
    try:
        socket.setdefaulttimeout(timeout)
        addr_info = socket.getaddrinfo(hostname, None, socket.AF_UNSPEC, socket.SOCK_STREAM)
        for family, socktype, proto, canonname, sockaddr in addr_info:
            ip = sockaddr[0]
            if ip not in resolved_ips:
                resolved_ips.append(ip)

        if not resolved_ips:
            return False, [], "DNS lookup returned no IP addresses."

        if not allow_private:
            for ip in resolved_ips:
                if is_prohibited_ip(ip):
                    return False, resolved_ips, f"Hostname '{hostname}' resolved to prohibited address '{ip}' (SSRF blocked)."

        return True, resolved_ips, None
    except socket.gaierror as e:
        return False, [], f"DNS resolution failed: {e.strerror or 'Host not found'}"
    except Exception as e:
        return False, [], f"DNS resolution error: {str(e)}"
    finally:
        socket.setdefaulttimeout(old_timeout)
