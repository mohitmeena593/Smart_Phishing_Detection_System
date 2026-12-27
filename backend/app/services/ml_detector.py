import os
import json
from typing import Dict, Any, List, Tuple, Optional
import numpy as np
import joblib

from backend.ml.features import FEATURE_NAMES, extract_vector

MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "ml", "model.joblib")
METADATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "ml", "model_metadata.json")

_model_pipeline = None
_model_metadata = None


def load_model():
    """Load the trained machine learning pipeline and metadata."""
    global _model_pipeline, _model_metadata
    if _model_pipeline is not None:
        return _model_pipeline, _model_metadata

    if os.path.exists(MODEL_PATH):
        try:
            _model_pipeline = joblib.load(MODEL_PATH)
            if os.path.exists(METADATA_PATH):
                with open(METADATA_PATH, "r", encoding="utf-8") as f:
                    _model_metadata = json.load(f)
            return _model_pipeline, _model_metadata
        except Exception as e:
            print(f"[!] Warning: Failed to load ML model: {e}")
            return None, None
    return None, None


def predict_url_phishing_probability(url: str, features: Optional[Dict[str, Any]] = None) -> Tuple[float, List[Dict[str, str]], Dict[str, Any]]:
    """
    Predict the phishing probability using the calibrated ML model.
    Returns: (probability, indicators_list, debug_metadata)
    """
    model, metadata = load_model()
    indicators: List[Dict[str, str]] = []
    
    vec = extract_vector(url)
    X = np.array([vec], dtype=np.float32)

    if model is None:
        # Fallback to feature-based heuristic calculation if model file not available
        heuristic_score = 0.0
        if features:
            if features.get("is_ip_domain"):
                heuristic_score += 0.45
            if features.get("is_punycode"):
                heuristic_score += 0.35
            if features.get("has_brand_impersonation"):
                heuristic_score += 0.40
            if features.get("has_suspicious_tld"):
                heuristic_score += 0.25
            if features.get("has_at_symbol"):
                heuristic_score += 0.30
        phish_prob = min(round(heuristic_score, 4), 0.95)
        debug_meta = {
            "model_type": "HeuristicFallback",
            "feature_vector": vec,
            "calibrated": False
        }
    else:
        probs = model.predict_proba(X)[0]
        # Class 1 is Phishing
        phish_prob = round(float(probs[1]), 4)
        # Detect extreme predictions (0.0 or 1.0) which indicate the model may be dominated
        # by a single binary feature (commonly is_https in datasets where HTTP == phishing).
        is_extreme = phish_prob >= 0.9999 or phish_prob <= 0.0001
        debug_meta = {
            "model_type": metadata.get("model_type", "RandomForest") if metadata else "RandomForest",
            "metrics": metadata.get("metrics") if metadata else {},
            "calibrated": True,
            "is_extreme_prediction": is_extreme,
            "extreme_prediction_note": (
                "Model output is at a probability boundary (0% or 100%). "
                "This may indicate feature dominance (e.g. is_https) rather than a "
                "multi-feature phishing signal. The aggregated risk score should be "
                "interpreted alongside structural and threat intelligence evidence."
            ) if is_extreme else None,
        }

    # Add indicators based on calibrated probability threshold
    if phish_prob >= 0.75:
        indicators.append({
            "category": "Layer 3: Machine Learning",
            "severity": "high",
            "name": f"High ML Phishing Confidence ({phish_prob * 100:.1f}%)",
            "description": f"The Random Forest model classified this URL's lexical and structural vector as phishing with {phish_prob * 100:.1f}% confidence.",
            "evidence": f"P(Phishing) = {phish_prob}"
        })
    elif phish_prob >= 0.45:
        indicators.append({
            "category": "Layer 3: Machine Learning",
            "severity": "medium",
            "name": f"Moderate ML Phishing Likelihood ({phish_prob * 100:.1f}%)",
            "description": f"The statistical model identified moderate phishing characteristics ({phish_prob * 100:.1f}%).",
            "evidence": f"P(Phishing) = {phish_prob}"
        })

    return phish_prob, indicators, debug_meta
