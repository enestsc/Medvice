from fastapi import Header, HTTPException
from app.store import store
from app.models import Session

async def get_session(x_session_id: str = Header(alias="X-Session-Id")) -> Session:
    """
    Frontend her isteğe X-Session-Id header'ı ile gelsin.
    """
    sess = store.get(x_session_id)
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found or expired")
    return sess