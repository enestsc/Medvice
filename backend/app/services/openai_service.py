from openai import OpenAI

from app.settings import settings


class AIUnavailableError(RuntimeError):
    """Raised when the AI provider is not configured or cannot be reached."""


_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if not settings.ai_configured:
        raise AIUnavailableError("OPENAI_API_KEY is not configured on the server.")
    if _client is None:
        _client = OpenAI(api_key=settings.OPENAI_API_KEY)
    return _client


def complete(system: str, user: str, model: str | None = None, temperature: float = 0.2) -> str:
    """Simple chat completion (non-streaming)."""
    response = _get_client().chat.completions.create(
        model=model or settings.OPENAI_MODEL,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    return (response.choices[0].message.content or "").strip()
