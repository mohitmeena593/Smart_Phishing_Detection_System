# DEPLOYMENT RESUME PROMPT

Paste this prompt to continue deployment work in a new session.

---

## Resume Instructions

You are continuing production deployment preparation for the **Smart Phishing Detection System**.

**Project location:** `E:\BCA Cyber Security\PROJECT BY ME\Smart Phishing Detection System`
**Branch:** `deployment/production-readiness`
**Base commit:** `862e11f` (main)

### Before doing anything:
1. Run `git status` and verify you are on `deployment/production-readiness`
2. Read `DEPLOYMENT_MASTER_PLAN.md` for the full plan and checklist
3. Read `DEPLOYMENT_PROGRESS.md` for the latest completed task
4. Read `DEPLOYMENT_CHANGELOG.md` for all changes made so far
5. Inspect actual files to verify they match recorded state
6. Run `python -m pytest backend/tests/ -v --tb=short` from the project root to verify baseline

### Architecture:
- **Frontend:** React + TypeScript + Vite → deploy to Vercel
- **Backend:** FastAPI + Python 3.14 + SQLite + ML (model.joblib) → deploy to Railway or Render
- **AI:** Optional Ollama with deterministic fallback
- **Tests:** 163 backend tests (last verified passing)

### What is already completed:
- Phase 1: Repository audit, branch creation, all 4 deployment docs created

### What remains:
- Phase 3: Frontend API configuration (create config.ts, update api.ts, env files)
- Phase 4: Backend production config (host binding, CORS, Procfile, requirements.txt)
- Phase 5: Database persistence evaluation
- Phase 6: Model & Ollama compatibility verification
- Phase 7: Security hardening (CORS tightening, rate limiting)
- Phase 8: Full test suite + frontend build validation
- Phase 9: DEPLOYMENT.md, vercel.json, .env.example update, final report

### Critical rules:
- Never overwrite .env, database files, or model artifacts
- Never use `git reset --hard` or `git clean -fd`
- Never commit secrets
- Run tests after every code change
- Update DEPLOYMENT_PROGRESS.md after each phase
- Use `cmd /c` for npm commands (PowerShell blocks npm.ps1)
- Run pytest from project root, not from backend/

### Known blockers:
- `frontend/src/services/api.ts` line 9 hardcodes `http://127.0.0.1:8000/api/v1`
- `backend/app/main.py` line 40 has `allow_origins=["*"]`
- `backend/app/core/config.py` line 10 defaults HOST to `127.0.0.1`
- No rate limiting middleware
- No `requirements.txt` at project root

### Next action:
Create `frontend/src/config.ts` with Vite environment variable support, then update `api.ts`.
