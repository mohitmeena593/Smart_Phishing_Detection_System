import os
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application configuration loaded from environment variables or .env file.
    """
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ]

    # Database (use writable /tmp on Vercel serverless; local file otherwise)
    DATABASE_PATH: str = "/tmp/phishing_detector.db" if os.environ.get("VERCEL") else "phishing_detector.db"

    # Ollama Local AI
    OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "llama3.2:3b"
    OLLAMA_FALLBACK_MODEL: str = "phi3:mini"
    OLLAMA_TIMEOUT_SECONDS: float = 12.0

    # Threat Intelligence Feeds
    SAFE_BROWSING_API_KEY: Optional[str] = None

    # Security & SSRF Protection
    ALLOW_PRIVATE_IPS: bool = False
    DNS_TIMEOUT_SECONDS: float = 3.0
    HTTP_TIMEOUT_SECONDS: float = 5.0
    MAX_REDIRECTS: int = 5
    MAX_PAYLOAD_BYTES: int = 1048576  # 1MB limit

    # Privacy Defaults
    MASK_PRIVATE_DATA_IN_HISTORY: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
