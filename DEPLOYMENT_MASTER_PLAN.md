# DEPLOYMENT MASTER PLAN — Smart Phishing Detection System

> Rajasthan Police Hackathon PS01 · SECURE CONNECTION ESTABLISHED // CREATED BY MOHIT MEENA

## 1. Project Objectives

Deploy the Smart Phishing Detection System as a publicly accessible web application:
- **Frontend** → Vercel (React + TypeScript + Vite)
- **Backend** → Railway / Render (FastAPI + Python 3.14)
- **Database** → PostgreSQL (managed) or SQLite with persistent disk
- **ML** → Existing Random Forest model (model.joblib, ~12k training samples)
- **AI** → Optional Ollama; deterministic fallback guaranteed

## 2. Deployment Architecture

```
┌────────────────┐    HTTPS     ┌──────────────────┐    SQLite/PG     ┌──────┐
│  Vercel CDN    │───────────►  │  Railway/Render   │  ◄────────────►  │  DB  │
│  (Frontend)    │              │  (FastAPI+ML)     │                  └──────┘
│  React SPA     │              │  uvicorn 0.0.0.0  │
└────────────────┘              │  + model.joblib   │
                                │  + Ollama(opt)    │
                                └──────────────────┘
```

## 3. Task Checklist

### Phase 1: Repository Audit & Checkpoint
- [x] Inspect project structure, git status, branches
- [x] Identify all localhost references (backend: 7, frontend: 1 critical)
- [x] Identify deployment configs (.env.example, .gitignore — good)
- [x] Verify ML model artifact exists (backend/ml/model.joblib)
- [x] Verify database file exists (phishing_detector.db)
- [x] Verify no .env committed to git history
- [x] Create `deployment/production-readiness` branch
- [x] Record current state in this document

### Phase 2: Architecture Decision
- [x] Evaluate backend hosting platforms
- [x] Document trade-offs and recommendation

### Phase 3: Frontend API Configuration
- [ ] Create `frontend/src/config.ts` with env-based API URL
- [ ] Update `frontend/src/services/api.ts` to use config
- [ ] Create `frontend/.env.development` for local dev
- [ ] Create `frontend/.env.production` with placeholder
- [ ] Verify frontend build succeeds

### Phase 4: Backend Production Configuration
- [ ] Update `config.py` to support `0.0.0.0` binding and dynamic CORS
- [ ] Create `Procfile` for Railway/Render
- [ ] Create production `requirements.txt` at project root
- [ ] Add gunicorn or uvicorn production worker config
- [ ] Verify health endpoint works correctly

### Phase 5: Database Persistence
- [ ] Evaluate SQLite persistence on selected platform
- [ ] Document PostgreSQL migration path if needed
- [ ] Verify DATABASE_PATH is configurable

### Phase 6: Model & Ollama Compatibility
- [ ] Verify model path is relative (not Windows-absolute)
- [ ] Verify Ollama timeout does not stall startup
- [ ] Verify fallback works without Ollama

### Phase 7: Security Hardening
- [ ] Tighten CORS from `*` to configured origins
- [ ] Add rate limiting middleware
- [ ] Verify SSRF protections (already strong)
- [ ] Verify no secrets in git history

### Phase 8: Tests & Validation
- [ ] Run backend test suite (baseline: 163 passed)
- [ ] Run frontend production build
- [ ] Verify all scanners work end-to-end

### Phase 9: Documentation & Final Report
- [ ] Create DEPLOYMENT.md
- [ ] Update .env.example for production
- [ ] Create vercel.json
- [ ] Write final readiness report

## 4. Files Changed

| File | Reason | Status |
|------|--------|--------|
| `DEPLOYMENT_MASTER_PLAN.md` | Created | ✅ |
| `DEPLOYMENT_PROGRESS.md` | Created | ✅ |
| `DEPLOYMENT_CHANGELOG.md` | Created | ✅ |
| `DEPLOYMENT_RESUME_PROMPT.md` | Created | ✅ |

## 5. Required Environment Variables

### Backend (.env)
```
HOST=0.0.0.0
PORT=8000
DEBUG=False
CORS_ORIGINS=https://your-frontend.vercel.app
DATABASE_PATH=phishing_detector.db
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.2:3b
OLLAMA_TIMEOUT_SECONDS=5.0
SAFE_BROWSING_API_KEY=<your-gsb-api-key-or-leave-empty>
ALLOW_PRIVATE_IPS=False
MASK_PRIVATE_DATA_IN_HISTORY=True
```

### Frontend (Vite .env.production)
```
VITE_API_BASE_URL=https://your-backend.example.com
```

## 6. Known Issues

1. **CORS is `allow_origins=["*"]`** — Must be tightened for production.
2. **Frontend `api.ts` hardcodes `http://127.0.0.1:8000`** — Will break in production.
3. **Backend binds to `127.0.0.1`** — Must bind to `0.0.0.0` for container/cloud.
4. **No rate limiting** — Public scanner API is abuse-vulnerable.
5. **No `requirements.txt` at project root** — Only `backend/requirements.txt`.
6. **`is_https` feature dominance** — 53.2% importance in model; documented limitation.
7. **No authentication** — All API endpoints are public.
