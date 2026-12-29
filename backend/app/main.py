import os
import sys

# Ensure repo root is on sys.path when Vercel runs with service root="backend"
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from backend.app.core.config import settings
from backend.app.core.database import init_db
from backend.app.services.ml_detector import load_model
from backend.app.api.v1.router import api_v1_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    print("[*] Initializing database...")
    await init_db()
    print("[*] Pre-loading Machine Learning detection model...")
    load_model()
    print("[+] Smart Phishing Detection System backend ready.")
    yield
    # Shutdown actions
    print("[*] Shutting down backend.")


app = FastAPI(
    title="Smart Phishing Detection System API",
    description=(
        "Versioned REST API for multi-layered phishing detection combining lexical feature analysis, "
        "deterministic network & SSL security checks, Scikit-learn machine learning classification, "
        "threat intelligence feeds, and local Ollama LLM explanations."
    ),
    version="1.0.0",
    lifespan=lifespan
)

# CORS Middleware (supports Vite dev server http://localhost:5173 and local file:/// previews)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def payload_size_limit_middleware(request: Request, call_next):
    """Enforce maximum payload size to prevent DoS."""
    content_length = request.headers.get("content-length")
    if content_length:
        try:
            if int(content_length) > settings.MAX_PAYLOAD_BYTES:
                return JSONResponse(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    content={"detail": f"Payload size exceeds maximum allowed limit of {settings.MAX_PAYLOAD_BYTES} bytes."}
                )
        except ValueError:
            pass
    response = await call_next(request)
    return response


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "Input validation failed", "errors": exc.errors()}
    )


# Mount versioned API routes
app.include_router(api_v1_router)


@app.get("/", tags=["Root"])
async def root():
    return {
        "system": "Smart Phishing Detection System",
        "author": "Mohit Meena",
        "status": "online",
        "api_documentation": "/docs",
        "api_v1": "/api/v1"
    }
