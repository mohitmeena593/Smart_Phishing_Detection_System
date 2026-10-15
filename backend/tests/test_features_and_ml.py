import pytest
from backend.app.services.feature_extractor import extract_url_features, calculate_shannon_entropy
from backend.app.services.ml_detector import predict_url_phishing_probability


def test_shannon_entropy():
    # Constant string has 0 entropy
    assert calculate_shannon_entropy("aaaaaaa") == 0.0
    # Random text has higher entropy
    ent = calculate_shannon_entropy("d83f2a1b0c9e7")
    assert ent > 3.0


def test_feature_extractor_on_legitimate_url():
    url = "https://www.google.com/search?q=cybersecurity"
    features, indicators = extract_url_features(url)
    assert features["is_https"] == 1
    assert features["is_ip_domain"] == 0
    assert features["is_punycode"] == 0
    assert features["has_brand_impersonation"] == 0


def test_feature_extractor_on_phishing_url():
    url = "http://paypal.account-verify.suspicious-login.top/signin.php"
    features, indicators = extract_url_features(url)
    assert features["has_suspicious_tld"] == 1
    assert features["has_brand_impersonation"] == 1
    indicator_names = [i["name"] for i in indicators]
    assert any("Impersonation" in n for n in indicator_names)
    assert any("Top Level Domain" in n for n in indicator_names)


def test_ml_prediction_pipeline():
    # Trained Random Forest model check
    legit_url = "https://www.wikipedia.org"
    prob_legit, _, meta = predict_url_phishing_probability(legit_url)
    assert 0.0 <= prob_legit <= 1.0
    assert prob_legit < 0.40  # Should be classified as low risk

    phish_url = "http://192.168.1.1/paypal-update-account-security.php?id=verify"
    features, _ = extract_url_features(phish_url)
    prob_phish, inds, _ = predict_url_phishing_probability(phish_url, features)
    assert 0.0 <= prob_phish <= 1.0
    assert prob_phish >= 0.50  # Should be flagged
