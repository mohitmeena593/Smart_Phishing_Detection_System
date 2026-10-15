# Smart Phishing Detection System (Phase 1)
> **SECURE CONNECTION ESTABLISHED // CREATED BY [MOHIT MEENA](https://www.linkedin.com/in/mohit-meena-08a239332)**

A multi-layered cybersecurity defense platform combining lexical feature extraction, deterministic network/SSL verification, calibrated Scikit-learn machine learning, threat intelligence feeds, and local Ollama LLM explanations.

Designed with a modular, versioned REST API (`/api/v1`) ready for future browser extensions and mobile application integrations.

---

## 🛡️ Multi-Layered Detection Architecture

The system enforces a strict 7-layer defense-in-depth model. The local LLM never invents scan results, certificates, or DNS records; it solely explains grounded evidence produced by earlier security layers. If Ollama is offline, the core detection engine operates without interruption.

```
┌────────────────────────────────────────────────────────┐
│  Layer 1: URL & Content Lexical Feature Extraction      │
│  - 25 features (Length, Shannon entropy, Punycode, IP   │
│    host, excessive subdomains, brand keywords, ports)  │
├────────────────────────────────────────────────────────┤
│  Layer 2: Deterministic Network & Security Verification │
│  - Strict SSRF blocking (RFC 1918, loopback, metadata) │
│  - Safe DNS resolution & rebinding defense             │
│  - SSL/TLS certificate verification & expiration check │
│  - Hop-by-hop redirect verification (SSRF re-checked)  │
│  - RDAP / Domain age estimation (flags < 30 days old)  │
├────────────────────────────────────────────────────────┤
│  Layer 3: Machine Learning Model (Scikit-Learn)        │
│  - Random Forest Classifier (120 trees)                │
│  - Trained on authentic PhiUSIIL dataset (12,000 URLs) │
│  - Calibrated probability output & feature weights     │
├────────────────────────────────────────────────────────┤
│  Layer 4: Threat Intelligence Feeds                    │
│  - Curated malicious domain & signature cache          │
│  - Optional Google Safe Browsing v4 integration        │
│  - Rate-limited and cached (never claims safe if absent)│
├────────────────────────────────────────────────────────┤
│  Layer 5: Evidence Aggregator & Calibrated Scoring     │
│  - Transparent 0.0 - 100.0 risk score calculation      │
│  - Categories: Low, Medium, High, Critical, Inconclusive│
│  - Labels: Known Malicious, Likely Phishing, Suspicious,│
│    No Malicious Indicators Detected, Inconclusive      │
├────────────────────────────────────────────────────────┤
│  Layer 6: Local AI Explanations (Ollama)               │
│  - Primary Model: llama3.2:3b                          │
│  - Alternative: phi3:mini                              │
│  - Strictly grounded prompt with deterministic fallback│
├────────────────────────────────────────────────────────┤
│  Layer 7: Reactive Cyber User Interface                │
│  - Glassmorphic HUD matching reference design          │
│  - Real-time terminal streaming logs                   │
│  - URL scanner, SMS/WhatsApp scanner, Email analyzer   │
│  - Real-time SQLite scan audit history & privacy mode  │
└────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start Guide

### Prerequisites
- **Python 3.10+** (tested on Python 3.14)
- **Node.js v18+** & **npm**
- **Ollama** (optional, for local LLM explanations)

---

### Step 1: Clone & Configure Environment

```bash
git clone <repo-url>
cd "Smart Phishing Detection System"

# Copy environment template
cp .env.example .env
```

Review `.env`:
```ini
HOST=127.0.0.1
PORT=8000
DATABASE_PATH=phishing_detector.db
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.2:3b
OLLAMA_FALLBACK_MODEL=phi3:mini
# Optional Threat Intel key (leave blank to use built-in offline signatures)
SAFE_BROWSING_API_KEY=
```

---

### Step 2: Backend Setup & Execution

1. Install Python dependencies:
   ```bash
   pip install -r backend/requirements.txt
   ```

2. Run the automated test suite (15 unit & integration tests):
   ```bash
   pytest backend/tests -v
   ```

3. (Optional) Re-train or inspect the Machine Learning model:
   ```bash
   python -m backend.ml.train
   ```

4. Launch the FastAPI server:
   ```bash
   python backend/run.py
   ```
   *Backend is available at: `http://127.0.0.1:8000`*
   *Interactive Swagger Documentation: `http://127.0.0.1:8000/docs`*

---

### Step 3: Frontend Setup & Execution

1. Open a new terminal and navigate to the frontend:
   ```bash
   cd frontend
   npm install
   ```

2. Build for production or run the development server:
   ```bash
   # Production build verification
   npm run build

   # Start local dev server
   npm run dev
   ```
   *Access the web application at: `http://localhost:5173`*

---

### Step 4: Optional Local AI Setup (Ollama)

To enable local LLM cybersecurity triage explanations:

1. Download and install Ollama from [ollama.ai](https://ollama.ai).
2. Download the preferred lightweight model:
   ```bash
   ollama pull llama3.2:3b
   ```
3. Alternatively, download Phi-3 Mini:
   ```bash
   ollama pull phi3:mini
   ```
4. Start Ollama:
   ```bash
   ollama serve
   ```
   *If Ollama is not running, the system automatically falls back to the deterministic security explanation engine.*

---

## 📡 API Reference (`/api/v1`)

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/scan/url` | Submit URL for 6-layer phishing analysis |
| `POST` | `/api/v1/scan/message` | Inspect SMS/WhatsApp text for scam/urgency patterns |
| `POST` | `/api/v1/scan/email` | Inspect email headers, display name spoofing, and body |
| `GET` | `/api/v1/history` | Query persistent scan history with search and filters |
| `GET` | `/api/v1/history/stats` | Aggregated statistics strictly based on stored scans |
| `DELETE` | `/api/v1/history` | Clear all scan history for privacy |
| `GET` | `/api/v1/health` | Service health, DB connectivity, and Ollama status |
| `GET` | `/api/v1/settings` | Query active Ollama model and threat intel config |
| `POST` | `/api/v1/settings` | Switch active model (`llama3.2:3b` / `phi3:mini`) |

---

## 📊 Machine Learning Model Details

- **Dataset Source:** *PhiUSIIL Phishing URL Dataset* (Prasad & Chandra, 2023, published in Computers & Security / ScienceDirect).
- **Architecture:** Balanced Random Forest Classifier with 120 decision trees, feature scaling, and stratified 80/20 train/test split.
- **Evaluation on Unseen Test Set (2,400 samples):**
  - **Accuracy:** `99.58%`
  - **Precision:** `100.00%`
  - **Recall:** `99.17%`
  - **F1-Score:** `99.58%`
  - **False Positive Rate:** `0.00%`
- **Model Artifacts:**
  - `backend/ml/model.joblib`: Serialized Scikit-learn pipeline.
  - `backend/ml/model_metadata.json`: Feature importances, metrics, and dataset attribution.

---

## 🔒 Security & Privacy Engineering

- **SSRF Mitigation:** Blocks loopback (`127.0.0.0/8`, `::1`), RFC 1918 private ranges, carrier-grade NAT, and cloud metadata endpoints (`169.254.169.254`). Destination IPs are verified at DNS resolution and at every hop of HTTP redirects.
- **Privacy Masking:** PII and full submitted messages are masked prior to database persistence.
- **No Client Execution:** No JavaScript or executables from target websites are executed; only safe HEAD/GET requests with size limits and timeouts.
- **Zero Hallucination AI:** Prompts restrict the LLM to verified evidence; it cannot invent WHOIS or certificate data.

---

## 👤 Branding & Author

**SECURE CONNECTION ESTABLISHED // CREATED BY [MOHIT MEENA](https://www.linkedin.com/in/mohit-meena-08a239332)**  
LinkedIn Profile: [linkedin.com/in/mohit-meena-08a239332](https://www.linkedin.com/in/mohit-meena-08a239332)
