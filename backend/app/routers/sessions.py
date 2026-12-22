from fastapi import APIRouter, Depends
from app.deps import get_session
from app.store import store
from app.models import CreateSessionResp, SessionSnapshot

router = APIRouter(prefix="/sessions", tags=["sessions"])

@router.post("", response_model=CreateSessionResp)
def create_session():
    sess = store.create()
    return CreateSessionResp(session_id=sess.id)

@router.get("/me", response_model=SessionSnapshot)
def read_session(s=Depends(get_session)):
    # The id is the only key to the health history, so it travels in the
    # X-Session-Id header and never in the URL (URLs end up in access logs).
    return SessionSnapshot(
        id=s.id,
        stage=s.stage,
        patient=s.patient,
        history=s.history,
        created_at=s.created_at,
        last_used_at=s.last_used_at,
    )
