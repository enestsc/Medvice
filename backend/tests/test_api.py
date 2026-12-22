import io
import logging

import pytest

from app.routers.labs import _compute_status, _parse_range, _extract_questions, _detect_critical


def test_health_reports_ai_state(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"ok": True, "ai_configured": True}


def test_session_lifecycle(client, sid):
    r = client.get("/sessions/me", headers={"X-Session-Id": sid})
    assert r.status_code == 200
    assert r.json()["id"] == sid
    assert client.get("/sessions/me", headers={"X-Session-Id": "nope"}).status_code == 404


def test_requires_session_header(client):
    r = client.post("/assessment/initial", json={"age": 30})
    assert r.status_code == 422


def test_unknown_session_is_404(client):
    r = client.post("/assessment/initial", json={"age": 30}, headers={"X-Session-Id": "nope"})
    assert r.status_code == 404


def test_initial_assessment_returns_ai_content(client, sid, fake_ai):
    r = client.post(
        "/assessment/initial",
        json={"age": 34, "gender": "female", "symptoms": "baş ağrısı", "duration": "2 gün"},
        headers={"X-Session-Id": sid},
    )
    assert r.status_code == 200
    assert "Ne zamandır" in r.json()["content"]
    assert len(fake_ai) == 1
    snap = client.get("/sessions/me", headers={"X-Session-Id": sid}).json()
    assert snap["stage"] == "initial_assessment"


def test_ai_unavailable_returns_503(client, sid, monkeypatch):
    from app.settings import settings

    monkeypatch.setattr(settings, "OPENAI_API_KEY", "")
    r = client.post("/assessment/initial", json={"age": 30, "symptoms": "x"}, headers={"X-Session-Id": sid})
    assert r.status_code == 503
    assert r.json()["code"] == "ai_unavailable"


def test_cors_allows_dev_origin(client):
    r = client.options(
        "/sessions",
        headers={"Origin": "http://localhost:8080", "Access-Control-Request-Method": "POST"},
    )
    assert r.headers.get("access-control-allow-origin") == "http://localhost:8080"


def test_cors_rejects_unknown_origin(client):
    r = client.options(
        "/sessions",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "POST"},
    )
    assert "access-control-allow-origin" not in r.headers


def test_no_health_data_in_logs(client, sid, fake_ai, capsys, caplog):
    caplog.set_level(logging.DEBUG)
    secret = "COK-GIZLI-SEMPTOM-12345"
    client.post(
        "/assessment/initial",
        json={"age": 40, "symptoms": secret},
        headers={"X-Session-Id": sid},
    )
    bad = client.post(
        "/assessment/initial", json={"age": secret}, headers={"X-Session-Id": sid}
    )
    assert bad.status_code == 422
    assert secret not in bad.text
    out = capsys.readouterr()
    assert secret not in out.out + out.err + caplog.text


def test_upload_rejects_non_pdf(client, sid):
    r = client.post(
        "/labs/upload-pdf",
        files={"file": ("notes.txt", io.BytesIO(b"hello"), "text/plain")},
        headers={"X-Session-Id": sid},
    )
    assert r.status_code == 415


def test_upload_rejects_oversize(client, sid):
    big = io.BytesIO(b"0" * (10 * 1024 * 1024 + 1))
    r = client.post(
        "/labs/upload-pdf",
        files={"file": ("big.pdf", big, "application/pdf")},
        headers={"X-Session-Id": sid},
    )
    assert r.status_code == 413


def test_upload_rejects_corrupt_pdf(client, sid):
    r = client.post(
        "/labs/upload-pdf",
        files={"file": ("bad.pdf", io.BytesIO(b"not a pdf"), "application/pdf")},
        headers={"X-Session-Id": sid},
    )
    assert r.status_code == 422


def _text_pdf(text: str) -> bytes:
    """Build a minimal one-page PDF containing `text`."""
    stream = f"BT /F1 12 Tf 20 100 Td ({text}) Tj ET".encode()
    objects = [
        b"<</Type/Catalog/Pages 2 0 R>>",
        b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
        b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]/Contents 4 0 R"
        b"/Resources<</Font<</F1 5 0 R>>>>>>",
        b"<</Length %d>>stream\n%s\nendstream" % (len(stream), stream),
        b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>",
    ]
    out, offsets = b"%PDF-1.4\n", []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj%s endobj\n" % (number, body)
    xref = len(out)
    out += b"xref\n0 6\n0000000000 65535 f \n"
    out += b"".join(b"%010d 00000 n \n" % o for o in offsets)
    return out + b"trailer<</Size 6/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF" % xref


def test_upload_extracts_pdf_text(client, sid):
    r = client.post(
        "/labs/upload-pdf",
        files={"file": ("lab.pdf", io.BytesIO(_text_pdf("Hemoglobin 13.5")), "application/pdf")},
        headers={"X-Session-Id": sid},
    )
    assert r.status_code == 200
    assert "Hemoglobin 13.5" in r.json()["extracted_text"]


def test_upload_rejects_pdf_without_text(client, sid):
    r = client.post(
        "/labs/upload-pdf",
        files={"file": ("scan.pdf", io.BytesIO(_text_pdf("")), "application/pdf")},
        headers={"X-Session-Id": sid},
    )
    assert r.status_code == 422


def test_rate_limit_applies_to_posts(client, monkeypatch):
    from app.settings import settings

    monkeypatch.setattr(settings, "RATE_LIMIT_PER_MINUTE", 2)
    codes = [client.post("/sessions").status_code for _ in range(3)]
    assert codes == [200, 200, 429]
    assert client.get("/health").status_code == 200


@pytest.mark.parametrize(
    "base_url, expected",
    [("https://openrouter.ai/api/v1", {"provider": {"data_collection": "deny"}}), ("", None)],
)
def test_openrouter_requests_deny_data_collection(monkeypatch, base_url, expected):
    from types import SimpleNamespace

    from app.services import openai_service
    from app.settings import settings

    seen = {}

    def create(**kwargs):
        seen.update(kwargs)
        message = SimpleNamespace(content=" ok ")
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    monkeypatch.setattr(settings, "OPENAI_BASE_URL", base_url)
    monkeypatch.setattr(openai_service, "_get_client", lambda: client)
    assert openai_service.complete("s", "u") == "ok"
    assert seen["extra_body"] == expected


def test_lab_calls_do_not_multiply_previous_answers(client, sid, fake_ai):
    headers = {"X-Session-Id": sid}
    client.post(
        "/assessment/follow-up",
        json={"stage": "follow_up", "patientData": {"previousAnswers": ["a", "b"]}},
        headers=headers,
    )
    for _ in range(3):
        client.post("/labs/analyze", json={"patientData": {"age": 30}}, headers=headers)
    patient = client.get("/sessions/me", headers=headers).json()["patient"]
    assert patient["previousAnswers"] == ["a", "b"]


def test_oversized_inputs_are_rejected(client, sid):
    headers = {"X-Session-Id": sid}
    assert client.post("/chat/send", json={"message": "x" * 5000}, headers=headers).status_code == 422
    huge = {"message": "x" * 200_000}
    assert client.post("/chat/send", json=huge, headers=headers).status_code == 413


def test_cors_rejects_vercel_wildcard(client):
    r = client.options(
        "/sessions",
        headers={"Origin": "https://evil.vercel.app", "Access-Control-Request-Method": "POST"},
    )
    assert "access-control-allow-origin" not in r.headers


def test_range_and_status_helpers():
    assert _parse_range("12-16") == (12.0, 16.0)
    assert _parse_range("0,5 – 1,2") == (0.5, 1.2)
    assert _parse_range("garbage") == (None, None)
    assert _compute_status(10, "12-16") == "low"
    assert _compute_status(14, "12-16") == "normal"
    assert _compute_status(20, "12-16") == "high"
    assert _compute_status(None, "12-16") is None


def test_question_extraction_and_critical_detection():
    text = "Özet\n1) Ateşiniz var mı?\n2. İlaç kullanıyor musunuz?"
    assert _extract_questions(text) == ["Ateşiniz var mı?", "İlaç kullanıyor musunuz?"]
    assert _detect_critical("Göğüs ağrısı varsa 112'yi arayın")
    assert _detect_critical("her şey yolunda") == []
