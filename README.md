# Day 57 — System Design Lab

A GitHub-ready learning repository covering three classic distributed systems:

1. **URL Shortener** — FastAPI, PostgreSQL, Redis cache, Base62 IDs, HTTP redirects.
2. **Rate Limiter** — Redis-backed token bucket using an atomic Lua script.
3. **Notification Service** — FastAPI producer, RabbitMQ durable queue, background worker.

Includes full design docs, Mermaid diagrams, capacity calculations, trade-offs, and interview questions.

> Learning/reference implementation, not production-certified. The notification worker simulates delivery by logging; it does not send real messages. Production retries/DLQ, provider integration, authentication, migrations, observability, and deployment hardening are follow-up work.

## Requirements
- Python 3.11+
- Docker Desktop + Docker Compose
- PowerShell on Windows

## Setup

```powershell
docker compose up -d
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
Copy-Item .env.example .env
py -m app.db.init_db
```

If venv activation is blocked, use `py -m pip` without activating.

## Run API

```powershell
py -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`.

## Run notification worker

Open a second terminal:

```powershell
py -m workers.notification_worker
```

RabbitMQ management UI: `http://localhost:15672` (local demo credentials: guest/guest).

## Try the APIs

Create URL:
```powershell
$body = @{ original_url = "https://www.python.org/" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/urls -ContentType "application/json" -Body $body
```

Rate limiter:
```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/v1/rate-limit/demo-user
```

Queue notification:
```powershell
$body = @{ recipient = "demo@example.com"; channel = "email"; subject = "Hello"; message = "Queued demo notification" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/notifications -ContentType "application/json" -Body $body
```

## Tests

```powershell
py -m pytest -v
```

Unit tests cover Base62 and token-bucket wrapper behavior. Start PostgreSQL/Redis/RabbitMQ for API demos.

## Push to GitHub

Create an empty GitHub repository, then:

```powershell
git init
git add .
git commit -m "Build Day 57 system design lab"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Replace the remote URL. Never commit `.env`, passwords, tokens, or real recipient data.
