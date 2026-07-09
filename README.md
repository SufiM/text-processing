# Text Processing Service

An asynchronous text processing API built with **FastAPI**, **SQLAlchemy (async)**, and an in-memory job queue. It accepts text for processing, tracks job status, and returns results once processing completes. Authentication is handled via **JWT**.

---

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [API Overview](#api-overview)
- [Code Walkthrough](#code-walkthrough)
- [Testing](#testing)

---

## Features

- **Job Submission** — submit text for processing via `POST /jobs`.
- **Job Status Tracking** — check status (`pending`, `processing`, `completed`, `failed`) and results via `GET /jobs/{job_id}`.
- **JWT Authentication** — job endpoints require a valid bearer token.
- **Asynchronous Processing** — jobs are picked up and processed by background workers, not inline in the request.
- **In-Memory Queue** — `asyncio.Queue` connects the API layer to the worker(s).
- **SQLite Persistence** — job state and results are stored durably in a local SQLite database.

---

## Project Structure

```text
.
├── app/
│   ├── api/                # API routes (auth, jobs)
│   │   ├── auth.py
│   │   └── jobs.py
│   ├── schemas/            # Pydantic request/response schemas
│   │   ├── auth.py
│   │   └── job.py
│   ├── config.py           # App configuration (pydantic-settings)
│   ├── core/
│   │   ├── exceptions.py   # Custom application exceptions
│   │   ├── logging.py      # Logging setup
│   │   └── security.py     # JWT encode/decode utilities
│   ├── db/
│   │   ├── database.py     # DB session + init
│   │   └── models.py       # SQLAlchemy models (JobModel, JobStatus)
│   ├── dependencies.py     # FastAPI DI (session, current user, worker, job service)
│   ├── main.py             # App instance + lifespan management
│   ├── processing/
│   │   ├── base.py
│   │   └── text_processor.py # TextProcessorBase, MockTextProcessor
│   └── services/
│       ├── job_service.py  # Job orchestration logic
│       └── worker.py       # JobQueueWorker background consumer
├── tests/
│   ├── conftest.py         # Fixtures: client, auth_token
│   ├── test_auth.py
│   ├── test_processing.py
│   └── test_jobs.py
├── DESIGN.md               # System design and architecture notes
├── .env.example
├── pyproject.toml
├── uv.lock
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.11+ (3.12 or 3.13 recommended for best greenlet compatibility)
- `uv` (recommended)

### Installation

#### Using `uv`:
```bash
git clone <repository-url>
cd <repository-directory>
uv venv
source .venv/bin/activate 
uv sync
```
---

## Configuration

Copy the example environment file and adjust as needed:

```bash
cp .env.example .env
```

**Example .env:**

```dotenv
SECRET_KEY=your_super_secret_key_for_jwt
DATABASE_URL=sqlite+aiosqlite:///./jobs.db
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
LOG_LEVEL=INFO
WORKER_CONCURRENCY=4
QUEUE_MAX_SIZE=100
```

| Variable | Description                                  |
| :--- |:---------------------------------------------|
| **SECRET_KEY** | Secret used to sign JWT tokens               |
| **ALGORITHM** | JWT signing algorithm (default HS256)        |
| **ACCESS_TOKEN_EXPIRE_MINUTES** | Token TTL in minutes                         |
| **LOG_LEVEL** | Logging verbosity (DEBUG, INFO, WARNING, …)  |
| **WORKER_CONCURRENCY** | Number of concurrent background worker tasks |
| **QUEUE_MAX_SIZE** | Max size of the in-memory job queue          |
| **DATABASE_URL** | THE DATABASE URL                             |


---

## Running the Application

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`.
Interactive docs: `http://localhost:8000/docs`.

---

## API Overview

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| **POST** | `/auth/login` | No | Authenticate and receive a JWT access token |
| **POST** | `/jobs` | Yes | Submit text for processing, returns `job_id` |
| **GET** | `/jobs/{job_id}` | Yes | Get status/result of a job |
| **GET** | `/health` | No | Health check |

### Example flow:

**1. Login**
```bash
curl -X POST http://localhost:8000/auth/login -H "Content-Type: application/json" -d '{"username": "testuser", "password": "testpass"}'
```

**2. Submit a job (use token from step 1)**
```bash
curl -X POST http://localhost:8000/jobs -H "Authorization: Bearer <TOKEN>" -H "Content-Type: application/json" -d '{"text": "some text to process"}'
```

**3. Check status**
```bash
curl http://localhost:8000/jobs/<job_id> -H "Authorization: Bearer <TOKEN>"
```

---

## Code Walkthrough

### app/main.py
Creates the FastAPI app and includes routers from app/api/. Defines a lifespan context manager that initializes the DB, constructs the worker, and manages lifecycle.

### app/api/auth.py
POST /auth/login — validates credentials and returns a JWT access token.

### app/api/jobs.py
POST /jobs — accepts text, delegates to JobService.submit_job(...).
GET /jobs/{job_id} — fetches job status/result via JobService.get_job(...).

### app/config.py
Loads settings from environment variables using `pydantic-settings`.

### app/core/
`exceptions.py` — Custom exceptions.
`logging.py` — Setup logging.
`security.py` — JWT encode/decode helpers.

### app/db/
`database.py` — Async engine/session setup.
`models.py` — JobModel (id, text, status, result, created_at, updated_at).

### app/dependencies.py
FastAPI dependencies (`get_session`, `get_current_user`, etc.) to provide DB sessions and service instances.

### app/processing/
`text_processor.py` — MockTextProcessor, which simulates work (asyncio.sleep).

### app/services/
`job_service.py` — Job orchestration logic.
`worker.py` — JobQueueWorker background consumer.

---

## Testing

The test suite uses `pytest` with `pytest-asyncio`, `httpx.AsyncClient`, and `asgi-lifespan`.

**Running the tests:**
```bash
# with uv
uv run pytest tests/ -v

# with pip/venv
pytest tests/ -v
```


