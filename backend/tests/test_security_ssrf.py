import pytest
from backend.app.core.security import validate_url, is_prohibited_ip, resolve_hostname_safely


def test_prohibited_ip_ranges():
    """Verify detection of RFC 1918, loopback, and cloud metadata IPs."""
    assert is_prohibited_ip("127.0.0.1") is True
    assert is_prohibited_ip("10.0.0.5") is True
    assert is_prohibited_ip("192.168.1.1") is True
    assert is_prohibited_ip("172.16.0.1") is True
    assert is_prohibited_ip("169.254.169.254") is True  # Cloud metadata
    assert is_prohibited_ip("::1") is True
    assert is_prohibited_ip("8.8.8.8") is False  # Public Google DNS
    assert is_prohibited_ip("1.1.1.1") is False  # Public Cloudflare DNS


def test_validate_url_schemes():
    """Verify only HTTP and HTTPS schemes are allowed."""
    ok, err, _ = validate_url("ftp://example.com/file.txt")
    assert ok is False
    assert "Unsupported scheme" in err

    ok, err, _ = validate_url("file:///etc/passwd")
    assert ok is False

    ok, err, _ = validate_url("https://www.example.com")
    assert ok is True
    assert err is None


def test_ssrf_hostname_and_credential_blocking():
    """Verify localhost, embedded credentials, and metadata hostnames are blocked."""
    ok, err, _ = validate_url("http://localhost:8080/admin")
    assert ok is False
    assert "SSRF blocked" in err

    ok, err, _ = validate_url("http://127.0.0.1/status")
    assert ok is False
    assert "SSRF blocked" in err

    ok, err, _ = validate_url("http://user:password@legitimate.com")
    assert ok is False
    assert "embedded credentials" in err


def test_dns_resolution_ssrf_safety():
    """Verify resolve_hostname_safely flags prohibited IP destinations."""
    # Direct loopback IP
    ok, ips, err = resolve_hostname_safely("127.0.0.1", allow_private=False)
    assert ok is False
    assert "prohibited" in err.lower()
