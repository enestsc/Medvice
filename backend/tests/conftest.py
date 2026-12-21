import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("OPENAI_API_KEY", "test-key")

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.rate_limit import hits


@pytest.fixture(autouse=True)
def _reset_rate_limit():
    hits.clear()


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def sid(client):
    r = client.post("/sessions")
    assert r.status_code == 200
    return r.json()["session_id"]


@pytest.fixture()
def fake_ai(monkeypatch):
    """Replace the OpenAI call everywhere it was imported."""
    calls = []

    def _fake(system, user, model=None, temperature=0.2):
        calls.append({"system": system, "user": user})
        return "1) Ne zamandır devam ediyor?\n2) Ateşiniz var mı?"

    for mod in ("app.routers.assessment", "app.routers.labs", "app.routers.chat"):
        monkeypatch.setattr(f"{mod}.complete", _fake)
    return calls
