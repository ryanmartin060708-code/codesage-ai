# CodeSage AI — Intelligent Code Reviews

> An AI-powered, self-hosted code review platform combining static analysis engines (Pylint, Bandit, ESLint, Checkstyle, Semgrep) with local LLMs via Ollama and a ChromaDB RAG index to deliver automated security, quality, and architecture reviews for GitHub repositories and pull requests.

---

## Table of Contents

1. [Features](#-features)
2. [Architecture](#-architecture)
3. [Tech Stack](#-tech-stack)
4. [File Structure](#-file-structure)
5. [Prerequisites](#-prerequisites)
6. [Running with Docker (Recommended)](#-running-with-docker-recommended)
7. [Running Manually (Without Docker)](#-running-manually-without-docker)
8. [Environment Variables](#-environment-variables)
9. [Pulling Ollama Models](#-pulling-ollama-models)
10. [Scoring Algorithm](#-scoring-algorithm)
11. [API Reference](#-api-reference)
12. [Running Tests](#-running-tests)
13. [Troubleshooting](#-troubleshooting)

---

## ✨ Features

| Feature | Description |
|---|---|
| **Repository Review** | Paste a GitHub URL — CodeSage clones it, detects language, and runs a full scan |
| **Static Analysis** | Pylint, Bandit, ESLint, Checkstyle, Semgrep adapters run in parallel |
| **AI Review Engine** | Local LLM (Ollama) reviews each file for security, SOLID, design, performance |
| **PR Diff Review** | Paste raw `git diff` output and get inline line-level AI comments |
| **Scoring System** | Security / Quality / Maintainability / Testing scored 0–100 |
| **RAG Code Chat** | Ask questions about any repo — context retrieved from ChromaDB vector index |
| **Test Generator** | AI generates unit tests for Python, Java, and JavaScript |
| **Admin Panel** | User management, system analytics, and audit logs |
| **JWT Auth** | Register / login / refresh tokens with role-based access (user / admin) |

---

## 🏗️ Architecture

```
                  ┌──────────────┐
                  │  Web Browser │
                  └──────┬───────┘
                         │  HTTP :80
                         ▼
                  ┌──────────────┐
                  │ Nginx Proxy  │
                  └──────┬───────┘
          ┌──────────────┴──────────────┐
          │  /  (frontend)              │  /api/v1/  (backend)
          ▼                             ▼
   ┌─────────────┐               ┌─────────────┐
   │ Next.js 15  │               │  FastAPI    │
   │  :3000      │               │  :8000      │
   └─────────────┘               └──────┬──────┘
                                        │
          ┌──────────┬───────────────────┼────────────────┐
          ▼          ▼                   ▼                ▼
   ┌──────────┐ ┌───────────┐    ┌─────────────┐  ┌──────────────┐
   │ Postgres │ │ ChromaDB  │    │  /app/repos │  │  Ollama LLM  │
   │  :5432   │ │  :8000    │    │  (cloned)   │  │  :11434      │
   └──────────┘ └───────────┘    └─────────────┘  └──────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 15, TypeScript, Tailwind CSS, TanStack React Query, Zustand |
| Backend | FastAPI, Python 3.12, SQLAlchemy v2, Alembic, Pydantic v2, GitPython |
| Database | PostgreSQL 15 |
| Vector DB | ChromaDB 0.5 |
| AI / LLM | Ollama, Qwen 2.5 Coder (7B), nomic-embed-text |
| Static Analysis | Pylint, Bandit, ESLint, Checkstyle, Semgrep |
| Auth | JWT + Refresh Tokens, bcrypt |
| Infrastructure | Docker, Docker Compose, Nginx |
| CI/CD | GitHub Actions |

---

## 📁 File Structure

```
codesageai/                           ← Project root
├── docker-compose.yml                ← All services definition
├── nginx.conf                        ← Reverse proxy config
├── README.md
│
├── .github/
│   └── workflows/
│       └── ci.yml                    ← CI pipeline (lint + test + build)
│
├── backend/                          ← FastAPI backend service
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── alembic.ini                   ← Alembic config
│   │
│   ├── alembic/                      ← Database migrations
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   │       └── 0001_initial.py       ← Initial schema migration
│   │
│   └── app/
│       ├── main.py                   ← FastAPI app entry point
│       │
│       ├── core/                     ← Config, DB session, security
│       │   ├── config.py             ← Pydantic settings (env vars)
│       │   ├── database.py           ← SQLAlchemy engine + session
│       │   └── security.py           ← JWT encode/decode, bcrypt
│       │
│       ├── models/                   ← SQLAlchemy ORM models
│       │   ├── base.py               ← Aggregated import for Alembic
│       │   ├── user.py
│       │   ├── repository.py
│       │   ├── review.py
│       │   ├── finding.py            ← ReviewFinding + PullRequestReview
│       │   ├── chat.py               ← ChatSession + ChatMessage
│       │   └── audit.py              ← AuditLog
│       │
│       ├── schemas/                  ← Pydantic request/response schemas
│       │   ├── user.py
│       │   ├── repository.py
│       │   ├── review.py
│       │   ├── finding.py
│       │   ├── chat.py
│       │   └── admin.py
│       │
│       ├── repositories/             ← Database abstraction (CRUD) layer
│       │   ├── base.py               ← Generic BaseRepository[T]
│       │   ├── user.py
│       │   ├── repository.py
│       │   ├── review.py
│       │   └── chat.py
│       │
│       ├── api/                      ← HTTP route handlers
│       │   ├── deps.py               ← JWT auth dependencies
│       │   └── v1/
│       │       ├── __init__.py       ← Assembles all sub-routers
│       │       ├── auth.py           ← /auth/*
│       │       ├── repositories.py   ← /repositories/*
│       │       ├── reviews.py        ← /reviews/*
│       │       ├── pull_requests.py  ← /pull-requests/*
│       │       ├── chat.py           ← /chat/*
│       │       └── admin.py          ← /admin/*
│       │
│       ├── services/                 ← Core business logic
│       │   ├── cloner.py             ← Git clone + language detection
│       │   ├── diff_parser.py        ← Unified diff hunk parser
│       │   ├── review_orchestrator.py← Runs analyzers + AI + scores
│       │   └── scoring.py            ← 0-100 scoring formula
│       │
│       ├── analyzers/                ← Static analysis adapters
│       │   ├── base.py               ← Abstract BaseAnalyzer
│       │   ├── pylint.py             ← Python linter
│       │   ├── bandit.py             ← Python security scanner
│       │   ├── eslint.py             ← JS/TS linter
│       │   ├── checkstyle.py         ← Java style checker
│       │   ├── semgrep.py            ← Universal SAST scanner
│       │   └── __init__.py
│       │
│       ├── ai/                       ← AI engine & RAG
│       │   ├── ollama_client.py      ← Ollama REST client
│       │   ├── prompts.py            ← Review prompt templates
│       │   ├── review_pipeline.py    ← File chunking + LLM review
│       │   ├── rag_service.py        ← ChromaDB embeddings + query
│       │   └── __init__.py
│       │
│       ├── workers/
│       │   └── tasks.py              ← Background task runner
│       │
│       └── tests/
│           ├── conftest.py           ← SQLite test DB + fixtures
│           ├── test_auth.py          ← Auth endpoint tests
│           └── test_analyzers.py     ← Scoring logic tests
│
└── frontend/                         ← Next.js 15 frontend
    ├── Dockerfile
    ├── package.json
    ├── tsconfig.json
    ├── tailwind.config.ts
    ├── postcss.config.js
    │
    ├── app/                          ← Next.js App Router
    │   ├── globals.css               ← Design tokens + glassmorphism
    │   ├── layout.tsx                ← Root layout (Navbar + Providers)
    │   ├── page.tsx                  ← Root redirect (→ /dashboard)
    │   ├── providers.tsx             ← QueryClient + Auth hydration
    │   │
    │   ├── login/page.tsx
    │   ├── register/page.tsx
    │   ├── dashboard/page.tsx        ← Stats + charts overview
    │   ├── repositories/
    │   │   ├── page.tsx              ← Import + list repositories
    │   │   └── [id]/
    │   │       ├── page.tsx          ← Repo detail + review history
    │   │       └── diff/page.tsx     ← PR diff review form
    │   ├── reviews/
    │   │   └── [id]/page.tsx         ← Review report + findings table
    │   ├── chat/
    │   │   └── [repoId]/page.tsx     ← RAG chat interface
    │   └── admin/page.tsx            ← Admin console
    │
    ├── components/
    │   ├── Navbar.tsx
    │   └── Sidebar.tsx
    │
    ├── hooks/
    │   └── useQueries.ts             ← All React Query hooks
    │
    ├── services/
    │   └── api.ts                    ← Axios client + auto token refresh
    │
    └── store/
        └── authStore.ts              ← Zustand JWT auth state
```

---

## 📋 Prerequisites

Before running CodeSage AI, make sure you have the following installed:

| Tool | Minimum Version | Download |
|---|---|---|
| Docker Desktop | 24.x | https://docs.docker.com/get-docker/ |
| Docker Compose | v2.x (included in Docker Desktop) | Bundled with Docker Desktop |
| Git | Any recent version | https://git-scm.com/ |

> **Windows users**: Enable WSL2 backend in Docker Desktop settings for best performance.

> **RAM**: Ollama with `qwen2.5-coder:7b` requires at least **8 GB free RAM**. Use the 1.5B model for machines with 4 GB RAM (see [Pulling Ollama Models](#-pulling-ollama-models)).

---

## 🐳 Running with Docker (Recommended)

This is the simplest way to run the entire stack with one command.

### Step 1 — Clone the repository

```bash
git clone https://github.com/your-username/codesage-ai.git
cd codesage-ai
```

### Step 2 — (Optional) Create a `.env` file

A `.env` file lets you override defaults without editing `docker-compose.yml`. Create it in the project root:

```bash
# .env — place this in the clever-bohr/ root directory

# Database
POSTGRES_DB=codesage_db
POSTGRES_USER=codesage_user
POSTGRES_PASSWORD=codesage_password

# JWT — CHANGE THIS in production
JWT_SECRET=your_very_long_random_secret_key_here

# Ollama models — change model size here if needed
OLLAMA_MODEL=qwen2.5-coder:7b
OLLAMA_EMBEDDING_MODEL=nomic-embed-text

# Token expiry
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7
```

### Step 3 — Build and start all containers

```bash
docker compose up --build
```

> First run takes **5–15 minutes** to build Docker images. Subsequent starts are much faster.

Expected output when everything is healthy:
```
codesage_postgres   | database system is ready to accept connections
codesage_chromadb   | Application startup complete.
codesage_backend    | INFO:     Application startup complete.
codesage_frontend   | ✓ Ready on http://localhost:3000
codesage_nginx      | nginx: [notice] start worker processes
```

### Step 4 — Pull Ollama models (first run only)

After the containers are running, pull the required AI models into the Ollama container:

```bash
# Pull the coding LLM (7B — recommended)
docker exec -it codesage_ollama ollama pull qwen2.5-coder:7b

# Pull the embedding model (required for RAG chat)
docker exec -it codesage_ollama ollama pull nomic-embed-text
```

> This downloads ~4–5 GB of model weights. Run it once; they persist in the `ollama_data` Docker volume.

### Step 5 — Open the app

| Service | URL |
|---|---|
| **Web App (UI)** | http://localhost |
| **API (Swagger)** | http://localhost/docs |
| **OpenAPI JSON** | http://localhost/openapi.json |

### Step 6 — Register your account

1. Navigate to `http://localhost/register`
2. Create an account — the **first registered user automatically becomes Admin**
3. Log in and start importing repositories

### Stopping the stack

```bash
# Stop all containers (keeps data volumes)
docker compose down

# Stop and delete all data volumes (full reset)
docker compose down -v
```

---

## 🔧 Running Manually (Without Docker)

Use this approach for local development with hot-reloading.

### Prerequisites (Manual Mode)

Install the following on your machine:

| Tool | Notes |
|---|---|
| Python 3.12 | https://www.python.org/downloads/ |
| Node.js 20 | https://nodejs.org/ |
| PostgreSQL 15 | https://www.postgresql.org/download/ |
| Ollama | https://ollama.com/download |
| Java 17+ JRE | For Checkstyle (Java analysis). https://adoptium.net/ |
| Git | For repository cloning |

---

### Backend Setup

#### 1. Create a PostgreSQL database

```bash
# Connect to postgres
psql -U postgres

# Inside psql
CREATE DATABASE codesage_db;
CREATE USER codesage_user WITH PASSWORD 'codesage_password';
GRANT ALL PRIVILEGES ON DATABASE codesage_db TO codesage_user;
\q
```

#### 2. Install Python dependencies

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install packages
pip install -r requirements.txt

# Also install test packages
pip install pytest httpx
```

#### 3. Create a `.env` file inside the `backend/` folder

```bash
# backend/.env
DATABASE_URL=postgresql://codesage_user:codesage_password@localhost:5432/codesage_db
CHROMADB_HOST=localhost
CHROMADB_PORT=8000
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=qwen2.5-coder:7b
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
JWT_SECRET=your_very_long_random_secret_key_here
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7
REPOS_DIR=./repos
CHECKSTYLE_JAR_PATH=/opt/checkstyle/checkstyle.jar
```

#### 4. Install static analysis tools

```bash
# Python analyzers (already in requirements.txt, but confirm)
pip install pylint bandit semgrep

# ESLint (requires Node.js)
npm install -g eslint @typescript-eslint/parser @typescript-eslint/eslint-plugin

# Checkstyle (Java)
mkdir -p /opt/checkstyle
curl -L -o /opt/checkstyle/checkstyle.jar \
  https://github.com/checkstyle/checkstyle/releases/download/checkstyle-10.15.0/checkstyle-10.15.0-all.jar
```

#### 5. Run database migrations

```bash
# Inside backend/ with venv activated
alembic upgrade head
```

#### 6. Start ChromaDB (in a separate terminal)

```bash
pip install chromadb
chroma run --host localhost --port 8000
```

#### 7. Start Ollama (in a separate terminal)

```bash
# Download and install Ollama from https://ollama.com/download
# Then pull models:
ollama pull qwen2.5-coder:7b
ollama pull nomic-embed-text

# Ollama starts automatically as a background service after installation
# Verify it's running:
ollama list
```

#### 8. Start the FastAPI backend

```bash
# Inside backend/ with venv activated
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Backend is now running at: `http://localhost:8000`
Swagger docs at: `http://localhost:8000/docs`

---

### Frontend Setup

#### 1. Install dependencies

```bash
cd frontend
npm install --legacy-peer-deps
```

#### 2. Start the development server

```bash
npm run dev
```

Frontend is now running at: `http://localhost:3000`

> **Note**: In manual mode, the frontend calls the backend directly at `localhost:8000`. You may need to update the `baseURL` in `frontend/services/api.ts` if ports differ from defaults.

---

## 🔑 Environment Variables

All backend settings are controlled by environment variables. Here is the full reference:

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `postgresql://...@localhost:5432/codesage_db` | PostgreSQL connection string |
| `CHROMADB_HOST` | `localhost` | ChromaDB host |
| `CHROMADB_PORT` | `8000` | ChromaDB port |
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama base URL |
| `OLLAMA_MODEL` | `qwen2.5-coder:7b` | LLM model name for code review |
| `OLLAMA_EMBEDDING_MODEL` | `nomic-embed-text` | Embedding model for RAG indexing |
| `JWT_SECRET` | *(set this!)* | Secret key for signing JWT tokens |
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Access token lifetime in minutes |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Refresh token lifetime in days |
| `REPOS_DIR` | `/app/repos` | Directory where repos are cloned |
| `CHECKSTYLE_JAR_PATH` | `/opt/checkstyle/checkstyle.jar` | Path to Checkstyle JAR file |

---

## 🤖 Pulling Ollama Models

CodeSage uses two Ollama models:

| Model | Purpose | Size | RAM Required |
|---|---|---|---|
| `qwen2.5-coder:7b` | Code review + PR analysis | ~4.5 GB | 8 GB+ |
| `qwen2.5-coder:1.5b` | Lighter alternative | ~1 GB | 4 GB+ |
| `deepseek-coder:6.7b` | Alternative coder model | ~4 GB | 8 GB+ |
| `nomic-embed-text` | RAG vector embeddings | ~274 MB | Any |

**To switch models**, set `OLLAMA_MODEL` in your `.env` or `docker-compose.yml`:

```bash
# Example: use the lighter 1.5B model
OLLAMA_MODEL=qwen2.5-coder:1.5b
```

Then pull the model in Docker:
```bash
docker exec -it codesage_ollama ollama pull qwen2.5-coder:1.5b
```

Or locally:
```bash
ollama pull qwen2.5-coder:1.5b
```

---

## 🛡️ Scoring Algorithm

Each completed review produces four dimension scores and an overall score, all in the range `0–100`.

**Deduction table per finding:**

| Severity | Points Deducted |
|---|---|
| `critical` | −15 |
| `high` | −10 |
| `medium` | −5 |
| `low` | −2 |
| `info` | 0 |

**Category → Score dimension mapping:**

| Finding Category | Affects Score |
|---|---|
| `security` | Security Score |
| `testing` | Testing Score |
| `maintainability`, `solid`, `design` | Maintainability Score |
| `performance`, `readability`, `documentation` | Quality Score |

**Overall Score formula (weighted average):**

```
Overall = (Security × 0.40) + (Maintainability × 0.30) + (Quality × 0.20) + (Testing × 0.10)
```

---

## 📖 API Reference

Swagger UI is available at `http://localhost/docs` when running via Docker.

### Auth

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/auth/register` | Register new user (first user = admin) |
| `POST` | `/api/v1/auth/login` | Login — returns access + refresh tokens |
| `POST` | `/api/v1/auth/refresh` | Issue new tokens using refresh token |
| `GET` | `/api/v1/auth/me` | Get current user profile |
| `POST` | `/api/v1/auth/logout` | Logout (logs audit trail) |

### Repositories

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/repositories/` | List all user repositories |
| `POST` | `/api/v1/repositories/` | Import repo by GitHub URL (clones it) |
| `GET` | `/api/v1/repositories/{id}` | Get repository details |
| `DELETE` | `/api/v1/repositories/{id}` | Remove repository + local files |
| `GET` | `/api/v1/repositories/{id}/reviews` | List reviews for a repository |

### Reviews

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/reviews/{repo_id}` | Trigger full background review |
| `GET` | `/api/v1/reviews/{id}` | Get review status + scores |
| `GET` | `/api/v1/reviews/{id}/findings` | Get all findings for a review |

### Pull Requests

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/pull-requests/{repo_id}/review` | Submit git diff for PR review |

### Chat (RAG)

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/chat/sessions/{repo_id}` | List chat sessions for a repository |
| `POST` | `/api/v1/chat/sessions` | Create a new chat session |
| `GET` | `/api/v1/chat/sessions/{id}/messages` | Get chat history |
| `POST` | `/api/v1/chat/sessions/{id}/messages` | Send message + get AI response |

### Admin

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/admin/stats` | System-wide metrics |
| `GET` | `/api/v1/admin/users` | List all users |
| `DELETE` | `/api/v1/admin/users/{id}` | Delete a user |
| `GET` | `/api/v1/admin/audit-logs` | Last 100 audit log entries |

---

## 🧪 Running Tests

### Backend tests (pytest)

```bash
cd backend

# Activate virtual environment first (manual mode)
source venv/bin/activate   # macOS/Linux
# or
venv\Scripts\activate      # Windows

# Run all tests
pytest app/tests/

# Run with verbose output
pytest app/tests/ -v

# Run a specific test file
pytest app/tests/test_auth.py -v
```

### Run tests inside Docker

```bash
docker exec -it codesage_backend pytest app/tests/ -v
```

---

## 🔍 Troubleshooting

### Docker containers fail to start

```bash
# Check logs for a specific service
docker compose logs backend
docker compose logs postgres
docker compose logs ollama

# Rebuild everything from scratch
docker compose down -v
docker compose up --build
```

### Backend can't connect to PostgreSQL

- Ensure `postgres` container is healthy before `backend` starts
- Check `DATABASE_URL` in your `.env` matches your PostgreSQL credentials
- On manual setup, verify PostgreSQL is running: `pg_ctl status`

### Ollama model not found / review returns empty results

```bash
# Check which models are downloaded
docker exec -it codesage_ollama ollama list

# Pull the missing model
docker exec -it codesage_ollama ollama pull qwen2.5-coder:7b
docker exec -it codesage_ollama ollama pull nomic-embed-text
```

### ChromaDB connection errors (RAG chat not working)

```bash
# Check ChromaDB container
docker compose logs chromadb

# Verify ChromaDB is reachable from backend
docker exec -it codesage_backend curl http://chromadb:8000/api/v1/heartbeat
```

### Repository clone fails

- Ensure the GitHub URL is a valid public repository URL
- Private repos require SSH key setup or a personal access token embedded in the URL
- Check that the `backend_repos` Docker volume has sufficient disk space

### Frontend shows blank page or network errors

- Verify Nginx is routing correctly: `docker compose logs nginx`
- Clear browser cache and localStorage (`F12 → Application → Local Storage → Clear All`)
- Confirm the backend `/api/v1/` route is reachable: `curl http://localhost/api/v1/`

### Port conflicts

If port `80`, `5432`, `8000`, or `11434` is already in use on your machine, edit `docker-compose.yml` and change the host-side port mapping:

```yaml
# Example: move nginx to port 8080
ports:
  - "8080:80"
```

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
