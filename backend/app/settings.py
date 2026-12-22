from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()


def _csv(name: str, default: str) -> list[str]:
    return [v.strip() for v in os.getenv(name, default).split(",") if v.strip()]


class Settings(BaseModel):
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    # Empty means api.openai.com; set it for OpenRouter or another compatible provider.
    OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "")
    # Comma-separated list of allowed browser origins (CORS).
    # Defaults cover the Vite dev server (8080), Vite default (5173) and the Docker frontend.
    CORS_ORIGINS: list[str] = _csv(
        "CORS_ORIGINS",
        "http://localhost:8080,http://127.0.0.1:8080,http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000",
    )
    # Kept for backwards compatibility with existing deployments (single origin).
    FRONTEND_ORIGIN: str = os.getenv("FRONTEND_ORIGIN", "")
    # Session TTL (seconds)
    SESSION_TTL: int = int(os.getenv("SESSION_TTL", "3600"))

    # POST requests allowed per client per minute (0 disables)
    RATE_LIMIT_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "30"))

    @property
    def ai_configured(self) -> bool:
        return bool(self.OPENAI_API_KEY.strip())


settings = Settings()
