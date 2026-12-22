from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from openai import OpenAIError
from pydantic import ValidationError

from app.body_limit import body_limit
from app.rate_limit import rate_limit
from app.settings import settings
from app.routers import sessions, assessment, labs, chat
from app.services.openai_service import AIUnavailableError
from app.store import store

logger = logging.getLogger("medvice")


async def janitor():
    while True:
        try:
            store.sweep()
        except Exception:
            logger.exception("Session cleanup failed")
        await asyncio.sleep(60)


@asynccontextmanager
async def lifespan(_: FastAPI):
    task = asyncio.create_task(janitor())
    if not settings.ai_configured:
        logger.warning("OPENAI_API_KEY is not set: AI endpoints will return 503.")
    try:
        yield
    finally:
        task.cancel()


app = FastAPI(title="Medvice Backend", version="0.2.0", docs_url="/docs", lifespan=lifespan)

# ==== CORS ====
allow_list = list(dict.fromkeys(filter(None, [*settings.CORS_ORIGINS, settings.FRONTEND_ORIGIN])))

app.middleware("http")(body_limit)
# Registered before CORS so that 429 responses still carry CORS headers.
app.middleware("http")(rate_limit)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==== Root & Health ====
@app.get("/")
def root():
    return {"status": "ok", "service": "medvice-backend"}


@app.get("/health")
def health():
    return {"ok": True, "ai_configured": settings.ai_configured}


# ==== Error handling (never log request bodies: they contain health data) ====
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.info("422 on %s (%d errors)", request.url.path, len(exc.errors()))
    return JSONResponse(status_code=422, content={"detail": jsonable(exc.errors())})


@app.exception_handler(ValidationError)
async def payload_validation_handler(request: Request, exc: ValidationError):
    # Raised inside endpoints that accept free-form dicts; without this it becomes a
    # 500 whose traceback includes the submitted values.
    logger.info("422 on %s (%d errors)", request.url.path, len(exc.errors()))
    return JSONResponse(status_code=422, content={"detail": jsonable(exc.errors())})


def jsonable(errors):
    # pydantic error dicts may contain non-serialisable ctx objects
    return [{k: (v if k != "ctx" else str(v)) for k, v in e.items() if k != "input"} for e in errors]


@app.exception_handler(AIUnavailableError)
async def ai_unavailable_handler(_: Request, exc: AIUnavailableError):
    return JSONResponse(status_code=503, content={"detail": str(exc), "code": "ai_unavailable"})


@app.exception_handler(OpenAIError)
async def openai_error_handler(_: Request, exc: OpenAIError):
    logger.error("OpenAI error: %s", type(exc).__name__)
    return JSONResponse(
        status_code=502,
        content={"detail": "The AI provider returned an error. Please try again.", "code": "ai_upstream_error"},
    )


# ==== Routers ====
app.include_router(sessions.router)
app.include_router(assessment.router)
app.include_router(labs.router)
app.include_router(chat.router)
