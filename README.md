# CodeSage AI - Intelligent Code Reviews

CodeSage AI is a production-ready, self-hosted code review and repository-aware chat assistant platform. It combines traditional static code analyzers (Pylint, Bandit, ESLint, Checkstyle, Semgrep) with local LLMs (via Ollama) and a ChromaDB-powered RAG search index to provide automated feedback on pull requests and code repositories.

---

## 🏗️ Architecture Layout

The platform uses a clean architecture with isolated frontend (Next.js), backend API service (FastAPI), database (PostgreSQL), vector database (ChromaDB), and local LLM (Ollama), routed via an Nginx reverse proxy.

```
                  ┌──────────────┐
                  │  Web Browser │
                  └──────┬───────┘
                         │ (HTTP / WS)
                         ▼
                  ┌──────────────┐
                  │ Nginx Proxy  │
                  └──────┬───────┘
          ┌──────────────┴──────────────┐
          │ (/)                         │ (/api/v1/)
          ▼                             ▼
   ┌─────────────┐               ┌─────────────┐
   │ Next.js UI  │               │ FastAPI App │
   └─────────────┘               └──────┬──────┘
                                        │
             ┌───────────┬──────────────┼──────────────┐
             ▼           ▼              ▼              ▼
       ┌──────────┐┌───────────┐ ┌─────────────┐┌──────────────┐
       │ Postgres ││ ChromaDB  │ │ Local Git   ││ Ollama LLM   │
       │ (Data)   ││ (Vectors) │ │ (Codebases)││ (AI Engine)  │
       └──────────┘└───────────┘ └─────────────┘└──────────────┘
```

---

## 🛠️ Tech Stack

- **Frontend**: Next.js 15 (App Router), TypeScript, Tailwind CSS, TanStack React Query, Zustand.
- **Backend**: FastAPI, SQLAlchemy (v2), Alembic, Pydantic, GitPython.
- **Static Analyzers**: Pylint, Bandit, ESLint, Checkstyle, Semgrep.
- **Vector DB / RAG**: ChromaDB, nomic-embed-text embeddings.
- **AI Models**: Qwen 2.5 Coder / DeepSeek Coder.
- **Proxy & Server**: Nginx, Docker, Docker Compose.

---

## 🚀 Getting Started (Docker Compose)

The entire workspace builds and runs with a single command.

### Prerequisites
1. Install [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/install/).
2. Ollama will start automatically inside Docker, but you need to pull the models once or let the backend pull them dynamically in the background:
   - Default Code Model: `qwen2.5-coder:7b` (Adjustable in `.env`)
   - Default Embeddings Model: `nomic-embed-text`

### Launch Configuration
From the project root directory, run:
```bash
docker compose up --build
```
This builds and starts the following containers:
- **`postgres`**: Storage for user metadata, files, findings and history.
- **`chromadb`**: Core vector store database.
- **`ollama`**: Runs local LLMs with GPU/CPU acceleration.
- **`backend`**: FastAPI endpoints and worker tasks executor.
- **`frontend`**: Next.js 15 UI client.
- **`nginx`**: Routes frontend to `http://localhost/` and backend to `http://localhost/api/v1/`.

---

## 🛡️ Static & AI Scoring Algorithm

For every review, CodeSage AI computes quality indexes from `0` (vulnerable) to `100` (clean) based on finding counts and weights:
- **Critical Severity**: -15 points per finding
- **High Severity**: -10 points per finding
- **Medium Severity**: -5 points per finding
- **Low Severity**: -2 points per finding

Category mapping is used to compute component metrics:
- **Security Score**: Deducts points from security findings.
- **Testing Score**: Deducts points from test file issues.
- **Maintainability Score**: Deducts points from SOLID/design pattern alerts.
- **Quality Score**: Deducts points from performance, readability, or docstring gaps.

Overall Score formula:
$$\text{Overall} = (\text{Security} \times 0.40) + (\text{Maintainability} \times 0.30) + (\text{Quality} \times 0.20) + (\text{Testing} \times 0.10)$$

---

## 📖 API Documentation

FastAPI exports comprehensive Swagger documentation. Once the backend is running, visit:
- Swagger Interactive documentation: `http://localhost/docs`
- OpenAPI JSON structure: `http://localhost/openapi.json`

### Key Routes
- **`POST /api/v1/auth/register`**: Register new user (First user becomes admin).
- **`POST /api/v1/auth/login`**: Authenticate and retrieve JWT Access/Refresh tokens.
- **`POST /api/v1/repositories/`**: Import new GitHub repository (clones repo on backend).
- **`POST /api/v1/reviews/{repo_id}`**: Enqueue background repository review scan.
- **`POST /api/v1/pull-requests/{repo_id}/review`**: Upload raw git diff block for inline line-comment PR review analysis.
- **`POST /api/v1/chat/sessions`**: Create a new repository RAG chat thread.

---

## 🧪 Testing

Run backend pytest suites locally:
```bash
cd backend
pytest app/tests/
```
