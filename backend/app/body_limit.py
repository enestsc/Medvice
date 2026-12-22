"""Reject oversized request bodies before they are read into memory."""
from fastapi import Request
from fastapi.responses import JSONResponse

MAX_UPLOAD_BODY = 11 * 1024 * 1024  # 10 MB file plus multipart overhead
MAX_JSON_BODY = 128 * 1024


async def body_limit(request: Request, call_next):
    if request.method == "POST":
        limit = MAX_UPLOAD_BODY if request.url.path == "/labs/upload-pdf" else MAX_JSON_BODY
        length = request.headers.get("content-length")
        if "chunked" in request.headers.get("transfer-encoding", "").lower():
            return JSONResponse(status_code=411, content={"detail": "Content-Length gerekli."})
        if length and (not length.isdigit() or int(length) > limit):
            return JSONResponse(status_code=413, content={"detail": "İstek çok büyük."})
    return await call_next(request)
