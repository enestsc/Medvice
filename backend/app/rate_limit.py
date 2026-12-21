"""Small in-memory per-client limit to protect the AI budget.

Enough for a single worker. Behind a reverse proxy, run uvicorn with
--forwarded-allow-ips so clients are told apart.
"""
import time
from collections import defaultdict, deque

from fastapi import Request
from fastapi.responses import JSONResponse

from app.settings import settings

hits: dict[str, deque[float]] = defaultdict(deque)


async def rate_limit(request: Request, call_next):
    limit = settings.RATE_LIMIT_PER_MINUTE
    if limit > 0 and request.method == "POST":
        now = time.monotonic()
        window = hits[request.client.host if request.client else "unknown"]
        while window and now - window[0] > 60:
            window.popleft()
        if len(window) >= limit:
            return JSONResponse(
                status_code=429,
                content={"detail": "Çok fazla istek gönderdiniz. Lütfen bir dakika bekleyin."},
                headers={"Retry-After": "60"},
            )
        window.append(now)
    return await call_next(request)
