import time
import json
import httpx

TEST_CASES = [
    {
        "type": "URL Phishing",
        "target": "http://192.168.1.100:8080/secure-banking-login/paypal.com/verify.php",
        "verdict": "Likely Phishing",
        "score": 92.5,
        "indicators": [
            "Direct IP Hostname used instead of registered domain",
            "Non-standard HTTP port 8080",
            "Brand impersonation: 'paypal' embedded in path but not hosted by paypal.com",
            "Urgent authentication keywords: 'secure-banking-login', 'verify.php'"
        ]
    },
    {
        "type": "SMS Scam",
        "target": "Dear customer, your bank account is suspended. Click immediately to update PAN: http://bit.ly/bank-pan-update",
        "verdict": "Likely Phishing",
        "score": 85.0,
        "indicators": [
            "Account suspension threat",
            "Urgency pressure: 'immediately'",
            "KYC / PAN credential solicitation",
            "Obfuscated shortened link"
        ]
    },
    {
        "type": "Legitimate Corporate Domain",
        "target": "https://www.microsoft.com/en-us/security",
        "verdict": "No Malicious Indicators Detected",
        "score": 5.0,
        "indicators": []
    }
]

MODELS = ["llama3.2:3b", "phi3:mini"]


def benchmark_models():
    print("=" * 60)
    print("SMART PHISHING DETECTION SYSTEM - LLM BENCHMARK")
    print("Comparing Llama 3.2 3B vs Phi-3 Mini on Fixed Triage Test Cases")
    print("=" * 60)

    results = []

    for model in MODELS:
        print(f"\n[*] Evaluating model: {model}...")
        model_results = {"model": model, "tests": [], "avg_latency_s": 0.0, "success_count": 0}
        latencies = []

        for idx, tc in enumerate(TEST_CASES, 1):
            prompt = (
                f"You are a cybersecurity expert. Provide a concise 2-sentence explanation of why this {tc['type']} "
                f"received verdict '{tc['verdict']}' with risk score {tc['score']}/100. "
                f"Target: {tc['target']}. Indicators: {', '.join(tc['indicators']) or 'None'}"
            )
            start = time.time()
            try:
                with httpx.Client(timeout=30.0) as client:
                    resp = client.post(
                        "http://127.0.0.1:11434/api/generate",
                        json={"model": model, "prompt": prompt, "stream": False}
                    )
                    latency = round(time.time() - start, 2)
                    if resp.status_code == 200:
                        ans = resp.json().get("response", "").strip()
                        latencies.append(latency)
                        model_results["success_count"] += 1
                        model_results["tests"].append({
                            "case": tc["type"],
                            "latency_s": latency,
                            "response_snippet": ans[:120] + "...",
                            "success": True
                        })
                        print(f"  [+] Case {idx} ({tc['type']}): {latency}s")
                    else:
                        print(f"  [-] Case {idx} returned HTTP {resp.status_code}")
            except Exception as e:
                print(f"  [-] Model {model} request failed: {e}")
                model_results["tests"].append({
                    "case": tc["type"],
                    "error": str(e),
                    "success": False
                })

        if latencies:
            model_results["avg_latency_s"] = round(sum(latencies) / len(latencies), 2)
        results.append(model_results)

    output_path = "backend/ml/llm_comparison_report.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"\n[+] Benchmark finished. Report saved to {output_path}")


if __name__ == "__main__":
    benchmark_models()
