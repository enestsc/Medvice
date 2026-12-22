<div align="center">

# 🩺 Medvice

**AI-assisted symptom assessment and lab report explanation**

[![CI](https://github.com/enestsc/Medvice/actions/workflows/ci.yml/badge.svg)](https://github.com/enestsc/Medvice/actions/workflows/ci.yml)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Python-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

**English** · [Türkçe](README.tr.md)

<img src="docs/screenshots/home.png" alt="Medvice home page" width="100%">

</div>

> [!NOTE]
> Portfolio project, not deployed and no longer actively developed. It is **not a medical device**:
> it does not diagnose and does not replace a doctor. In an emergency call 112 (or your local number).

## A guided symptom assessment

A short form collects the basics, then a chat asks follow-up questions.

| Describe the symptoms | Talk it through |
|:---:|:---:|
| <img src="docs/screenshots/symptom-form.png" alt="Symptom form, step 2 of 3"> | <img src="docs/screenshots/chat.png" alt="Follow-up chat"> |

## Lab reports in plain language

Upload a PDF report and get an explanation of the values outside the reference range.

<img src="docs/screenshots/lab-result.png" alt="Lab analysis result" width="100%">

## Works on phones

<p align="center">
  <img src="docs/screenshots/mobile-home.png" alt="Home on mobile" width="28%">
  &nbsp;
  <img src="docs/screenshots/mobile-form.png" alt="Symptom form on mobile" width="28%">
  &nbsp;
  <img src="docs/screenshots/mobile-lab.png" alt="Lab analysis on mobile" width="28%">
</p>

<sub>Screenshots use synthetic data. The AI replies in them are sample text for demonstration, not real model output. The interface is in Turkish.</sub>

## Architecture

```mermaid
flowchart LR
    U[Browser<br/>React + Vite] -->|REST| A[FastAPI backend]
    A -->|OpenAI-compatible API| M[OpenRouter / OpenAI]
    U -.->|optional| S[(Supabase<br/>chat messages)]
```

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, shadcn/ui |
| Backend | Python 3.11, FastAPI, pypdf |
| AI | OpenRouter (`openai/gpt-6-luna`) or any OpenAI-compatible API |
| Delivery | Docker Compose, nginx, GitHub Actions |

## Security and privacy

- Request bodies and health data are never written to logs
- Size limits on requests, uploads, text fields and session history
- Per-IP rate limiting to protect the AI budget
- Strict CORS allow-list; session ids travel in a header, not in URLs
- On OpenRouter, only providers that do not collect prompt data are used
- Backend tests cover these rules; dependencies are watched by Dependabot

Known limits: there is **no user authentication**, rate limits and sessions live in memory,
and health data is **sent to an external AI service**. Do not open it to real patients without
addressing these and the applicable law (KVKK, GDPR). See [SECURITY.md](SECURITY.md).

## Run it locally

```bash
git clone https://github.com/enestsc/Medvice.git
cd Medvice
cp backend/.env.example backend/.env   # put your OpenRouter key in OPENAI_API_KEY
docker compose up -d --build
```

Open <http://localhost:8080>. Stop with `docker compose down`.
If port 8001 is taken, prefix the command with `BACKEND_PORT=8002`.

<details>
<summary><b>Development without Docker, configuration and API</b></summary>

Requires Node.js 20.19+ and Python 3.11+.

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

| Variable | Where | Default | Description |
|---|---|---|---|
| `OPENAI_API_KEY` | `backend/.env` | none | Required for AI features; without it they return `503` |
| `OPENAI_BASE_URL` | `backend/.env` | OpenRouter in `.env.example` | OpenAI-compatible endpoint; empty means OpenAI |
| `OPENAI_MODEL` | `backend/.env` | `openai/gpt-6-luna` in `.env.example` | Model name |
| `CORS_ORIGINS` | `backend/.env` | local dev origins | Comma-separated allowed origins |
| `SESSION_TTL` | `backend/.env` | `3600` | Session lifetime (seconds) |
| `RATE_LIMIT_PER_MINUTE` | `backend/.env` | `30` | POST requests per client per minute (`0` disables) |
| `VITE_API_BASE` | `.env` | `http://localhost:8001` | Backend URL, baked in at build time |
| `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY` | `.env` | none | Optional chat message storage |

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Status, and whether AI is configured |
| `POST` | `/sessions` | Create a session (send its id as `X-Session-Id`) |
| `GET` | `/sessions/me` | Current session |
| `POST` | `/assessment/initial`, `/follow-up`, `/expert` | Symptom assessment |
| `POST` | `/chat/send` | Follow-up chat |
| `POST` | `/labs/upload-pdf`, `/analyze`, `/follow-up`, `/final` | Lab analysis |

Tests: `cd backend && pytest`, then `npm run lint && npm run build` in the root.

Revival checklist (Turkish): [docs/KURULUM.md](docs/KURULUM.md).

</details>
