import os
import json
import time
import numpy as np
import pandas as pd
from typing import Tuple, Dict, Any
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
import joblib

from backend.ml.features import FEATURE_NAMES, extract_vector

DATASET_PATH = r"E:\BCA Cyber Security\PROJECT BY ME\Raj Project\Datasets\PhiUSIIL_Phishing_URL_Dataset.csv"
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_FILE = os.path.join(OUTPUT_DIR, "model.joblib")
METADATA_FILE = os.path.join(OUTPUT_DIR, "model_metadata.json")


def load_dataset(sample_size_per_class: int = 7500) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
    """
    Load and clean balanced samples from PhiUSIIL phishing dataset.
    Label mapping: PhiUSIIL label 0 -> Phishing (1), label 1 -> Legitimate (0).
    """
    print(f"[*] Reading dataset from: {DATASET_PATH}")
    # Read chunk of dataset to gather balanced classes
    chunks = pd.read_csv(DATASET_PATH, usecols=["URL", "label"], chunksize=25000)
    
    phishing_urls = []
    legit_urls = []
    
    for chunk in chunks:
        chunk = chunk.dropna().drop_duplicates(subset=["URL"])
        phish_chunk = chunk[chunk["label"] == 0]["URL"].tolist()
        legit_chunk = chunk[chunk["label"] == 1]["URL"].tolist()
        
        phishing_urls.extend(phish_chunk)
        legit_urls.extend(legit_chunk)
        
        if len(phishing_urls) >= sample_size_per_class and len(legit_urls) >= sample_size_per_class:
            break

    phishing_sample = phishing_urls[:sample_size_per_class]
    legit_sample = legit_urls[:sample_size_per_class]
    
    print(f"[+] Collected {len(phishing_sample)} Phishing URLs and {len(legit_sample)} Legitimate URLs.")
    
    all_urls = phishing_sample + legit_sample
    # 1 for Phishing, 0 for Legitimate
    y = np.array([1] * len(phishing_sample) + [0] * len(legit_sample))
    
    print("[*] Extracting feature vectors using shared feature extractor...")
    start_time = time.time()
    X = np.array([extract_vector(u) for u in all_urls], dtype=np.float32)
    print(f"[+] Feature extraction completed in {time.time() - start_time:.2f}s. Shape: {X.shape}")

    stats = {
        "dataset_name": "PhiUSIIL Phishing URL Dataset (Prasad & Chandra, 2023)",
        "source": "Computers & Security / ScienceDirect",
        "license": "Academic / CC BY 4.0",
        "total_samples": len(all_urls),
        "phishing_samples": len(phishing_sample),
        "legitimate_samples": len(legit_sample)
    }
    return X, y, stats


def train_and_evaluate():
    """Execute training, baseline comparison, evaluation, and serialization."""
    X, y, dataset_info = load_dataset(sample_size_per_class=6000)

    # 80/20 Stratified Train/Test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    print(f"[*] Training samples: {X_train.shape[0]}, Test samples: {X_test.shape[0]}")

    # Baseline 1: Logistic Regression
    print("\n--- Evaluating Baseline: Logistic Regression ---")
    lr_pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(max_iter=1000, random_state=42))
    ])
    lr_pipe.fit(X_train, y_train)
    lr_preds = lr_pipe.predict(X_test)
    lr_acc = accuracy_score(y_test, lr_preds)
    lr_f1 = f1_score(y_test, lr_preds)
    print(f"Logistic Regression -> Acc: {lr_acc:.4f}, F1: {lr_f1:.4f}")

    # Model 2: Random Forest Classifier
    print("\n--- Training Main Model: Random Forest Classifier ---")
    rf_pipe = Pipeline([
        ("classifier", RandomForestClassifier(
            n_estimators=120,
            max_depth=16,
            min_samples_split=4,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        ))
    ])
    rf_pipe.fit(X_train, y_train)

    # Evaluation
    preds = rf_pipe.predict(X_test)
    probs = rf_pipe.predict_proba(X_test)[:, 1]

    acc = float(accuracy_score(y_test, preds))
    prec = float(precision_score(y_test, preds))
    rec = float(recall_score(y_test, preds))
    f1 = float(f1_score(y_test, preds))
    cm = confusion_matrix(y_test, preds).tolist()
    tn, fp, fn, tp = confusion_matrix(y_test, preds).ravel()
    fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0

    print("\n--- Model Evaluation Results on Unseen Test Set ---")
    print(f"Accuracy:  {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall:    {rec:.4f}")
    print(f"F1-Score:  {f1:.4f}")
    print(f"False Positive Rate (FPR): {fpr:.4f}")
    print("Confusion Matrix [[TN, FP], [FN, TP]]:", cm)

    # Feature Importance
    rf_model: RandomForestClassifier = rf_pipe.named_steps["classifier"]
    importances = rf_model.feature_importances_
    feat_importance_dict = {
        name: round(float(imp), 4)
        for name, imp in sorted(zip(FEATURE_NAMES, importances), key=lambda x: x[1], reverse=True)
    }

    # Save Model Pipeline
    print(f"\n[*] Saving trained model pipeline to {MODEL_FILE}")
    joblib.dump(rf_pipe, MODEL_FILE)

    # Save Metadata & Reproducibility Specs
    metadata = {
        "model_type": "RandomForestClassifier",
        "n_estimators": 120,
        "features": FEATURE_NAMES,
        "feature_importances": feat_importance_dict,
        "metrics": {
            "accuracy": round(acc, 4),
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1_score": round(f1, 4),
            "false_positive_rate": round(fpr, 4),
            "confusion_matrix": cm,
            "baseline_logistic_regression": {
                "accuracy": round(float(lr_acc), 4),
                "f1_score": round(float(lr_f1), 4)
            }
        },
        "dataset_attribution": dataset_info,
        "trained_at": time.strftime("%Y-%m-%d %H:%M:%SZ", time.gmtime()),
        "security_limitations": (
            "Machine learning URL classifications represent statistical probabilities based on lexical "
            "and structural indicators. New evasion techniques or domain shadowing may yield false negatives. "
            "ML must never be used in isolation without Layer 2 security verification and Layer 4 threat intelligence."
        )
    }

    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    print(f"[+] Metadata written to {METADATA_FILE}")
    print("[+] Model training pipeline completed successfully!")


if __name__ == "__main__":
    train_and_evaluate()
