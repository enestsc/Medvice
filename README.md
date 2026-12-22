<div align="center">

# Medvice

**AI-assisted symptom assessment and lab result explanation**

English · [Türkçe](README.tr.md)

![Medvice home page](docs/screenshots/home.jpg)

</div>

> [!WARNING]
> Medvice is **not a medical device**. It does not diagnose and does not replace a doctor.
> In an emergency call your local emergency number (112 in Türkiye and the EU, 911 in the US).

## Features

- **Symptom assessment**: a three-step form followed by a guided chat
- **Lab analysis**: upload a PDF report and get a plain-language explanation
- **Emergency notices** for warning signs
- **Docker setup** for the whole stack

The user interface and AI prompts are currently **Turkish only**.

| Symptom assessment | Lab analysis |
|---|---|
| ![Symptom form](docs/screenshots/symptom-assessment.jpg) | ![Lab analysis](docs/screenshots/lab-analysis.jpg) |

## Architecture

```
Browser (React + Vite) ──► FastAPI backend ──► OpenRouter / OpenAI API
        │
        └──► Supabase (optional: stores chat messages)
```

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, shadcn/ui |
| Backend | Python 3.11, FastAPI, pypdf |
| AI | OpenRouter (`openai/gpt-6-luna`) or any OpenAI-compatible API |

## Quick start with Docker

Clone the repository first:

```bash
git clone https://github.com/enestsc/Medvice.git
cd Medvice
```

```bash
cp backend/.env.example backend/.env   # then put your OpenRouter key in OPENAI_API_KEY
docker compose up -d --build
```

Open <http://localhost:8080>. API docs are at <http://localhost:8001/docs>.

If a port is taken:

```bash
BACKEND_PORT=8002 FRONTEND_PORT=8081 docker compose up -d --build
```

## Local development

Requires Node.js 20+ and Python 3.11+.

```bash
# backend
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8001
```

```bash
# frontend (second terminal, repository root)
npm install
npm run dev
```

## Configuration

| Variable | Where | Default | Description |
|---|---|---|---|
| `OPENAI_API_KEY` | `backend/.env` | none | Required for AI features; without it they return `503` |
| `OPENAI_BASE_URL` | `backend/.env` | OpenRouter in `.env.example` | OpenAI-compatible endpoint; empty means OpenAI |
| `OPENAI_MODEL` | `backend/.env` | `openai/gpt-6-luna` in `.env.example` | Model name |
| `CORS_ORIGINS` | `backend/.env` | local dev origins | Comma-separated allowed origins |
| `SESSION_TTL` | `backend/.env` | `3600` | Session lifetime (seconds) |
| `RATE_LIMIT_PER_MINUTE` | `backend/.env` | `30` | POST requests per client per minute (`0` disables) |
| `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY` | `.env` | none | Optional chat message storage |
| `VITE_API_BASE` | `.env` | `http://localhost:8001` | Backend URL, baked in at build time |

## API

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Status, and whether AI is configured |
| `POST` | `/sessions` | Create a session (send its id as `X-Session-Id`) |
| `POST` | `/assessment/initial`, `/follow-up`, `/expert` | Symptom assessment |
| `POST` | `/chat/send` | Follow-up chat |
| `POST` | `/labs/upload-pdf`, `/analyze`, `/follow-up`, `/final` | Lab analysis |

## Tests

```bash
cd backend && pytest
```

```bash
npm run lint && npm run build
```

## Privacy and known limitations

- Health data entered by users is **sent to an external AI service** (OpenRouter or OpenAI) for processing.
- Chat messages are stored only if you configure Supabase. There is no automatic deletion.
- Only PDFs that contain text are supported (no OCR for scans or photos).
- Backend sessions live in memory: they are lost on restart, and only one worker is supported.
- There is no user authentication. Rate limiting is per IP and in memory.

Do not open this to real patients before these points and the applicable law
(KVKK, GDPR) have been addressed. Setup and to-do checklist (Turkish): [docs/KURULUM.md](docs/KURULUM.md).
