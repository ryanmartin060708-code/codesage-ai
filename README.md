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

## 📁 File Structure

```
codesageai/
├── docker-compose.yml
├── nginx.conf
├── README.md
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── backend/
│   ├── alembic.ini
│   ├── Dockerfile
│   ├── requirements.txt
│   │
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   │       └── 0001_initial.py
│   │
│   └── app/
│       ├── main.py
│       │
│       ├── ai/
│       │   ├── __init__.py
│       │   ├── ollama_client.py       ← Ollama LLM interface
│       │   ├── prompts.py             ← Review prompt templates
│       │   ├── rag_service.py         ← ChromaDB RAG + embeddings
│       │   └── review_pipeline.py     ← AI analysis pipeline
│       │
│       ├── analyzers/
│       │   ├── __init__.py
│       │   ├── base.py                ← Abstract analyzer base
│       │   ├── bandit.py              ← Python security scanner
│       │   ├── checkstyle.py          ← Java style checker
│       │   ├── eslint.py              ← JS/TS linter
│       │   ├── pylint.py              ← Python linter
│       │   └── semgrep.py             ← Universal SAST scanner
│       │
│       ├── api/
│       │   ├── deps.py                ← JWT auth dependencies
│       │   └── v1/
│       │       ├── __init__.py
│       │       ├── admin.py
│       │       ├── auth.py
│       │       ├── chat.py
│       │       ├── pull_requests.py
│       │       ├── repositories.py
│       │       └── reviews.py
│       │
│       ├── core/
│       │   ├── config.py              ← Pydantic settings
│       │   ├── database.py            ← SQLAlchemy session
│       │   └── security.py            ← JWT + bcrypt helpers
│       │
│       ├── models/
│       │   ├── audit.py
│       │   ├── base.py
│       │   ├── chat.py
│       │   ├── finding.py
│       │   ├── repository.py
│       │   ├── review.py
│       │   └── user.py
│       │
│       ├── repositories/              ← DB abstraction layer
│       │   ├── base.py
│       │   ├── chat.py
│       │   ├── repository.py
│       │   ├── review.py
│       │   └── user.py
│       │
│       ├── schemas/                   ← Pydantic request/response
│       │   ├── admin.py
│       │   ├── chat.py
│       │   ├── finding.py
│       │   ├── repository.py
│       │   ├── review.py
│       │   └── user.py
│       │
│       ├── services/
│       │   ├── cloner.py              ← Git clone + language detect
│       │   ├── diff_parser.py         ← Git diff/patch parser
│       │   ├── review_orchestrator.py ← Combined review runner
│       │   └── scoring.py             ← 0-100 score calculator
│       │
│       ├── tests/
│       │   ├── conftest.py
│       │   ├── test_analyzers.py
│       │   └── test_auth.py
│       │
│       └── workers/
│           └── tasks.py               ← Background task runner
│
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── postcss.config.js
    ├── tailwind.config.ts
    ├── tsconfig.json
    │
    ├── app/
    │   ├── globals.css
    │   ├── layout.tsx
    │   ├── page.tsx                   ← Root redirect
    │   ├── providers.tsx
    │   │
    │   ├── admin/
    │   │   └── page.tsx
    │   ├── chat/
    │   │   └── [repoId]/
    │   │       └── page.tsx
    │   ├── dashboard/
    │   │   └── page.tsx
    │   ├── login/
    │   │   └── page.tsx
    │   ├── register/
    │   │   └── page.tsx
    │   ├── repositories/
    │   │   ├── page.tsx
    │   │   └── [id]/
    │   │       ├── page.tsx
    │   │       └── diff/
    │   │           └── page.tsx       ← PR diff review
    │   └── reviews/
    │       └── [id]/
    │           └── page.tsx
    │
    ├── components/
    │   ├── Navbar.tsx
    │   └── Sidebar.tsx
    │
    ├── hooks/
    │   └── useQueries.ts              ← React Query hooks
    │
    ├── services/
    │   └── api.ts                     ← Axios client + interceptors
    │
    └── store/
        └── authStore.ts               ← Zustand auth state
```

---

## 🚀 Getting Started (Docker Compose)

The entire workspace builds and runs with a single command. Below is every step needed to get CodeSage AI running on your device, from prerequisites to first login.

### Step 1: Install Prerequisites

1. **Install Docker Desktop** (includes Docker Compose):
   - Windows/Mac: [Download Docker Desktop](https://docs.docker.com/get-docker/)
   - Linux: [Install Docker Engine](https://docs.docker.com/engine/install/) + [Docker Compose plugin](https://docs.docker.com/compose/install/)
2. **Verify installation** by running:
   ```bash
   docker --version
   docker compose version
   ```
3. **Install Git** if you don't already have it:
   - [Git for Windows](https://git-scm.com/download/win)
   - Mac: `brew install git`
   - Linux: `sudo apt install git`
4. Ensure you have at least **8GB of free RAM** and **10GB of free disk space** (local LLMs and vector indexes are storage/memory intensive).

### Step 2: Clone the Repository

```bash
git clone https://github.com/ryanmartin060708-code/codesage-ai.git
cd codesageai
```

### Step 3: Configure Environment Variables

1. Copy the example environment file (create one if it doesn't exist yet):
   ```bash
   cp .env.example .env
   ```
2. Open `.env` in your editor and set the required values, for example:
   ```env
   # Database
   POSTGRES_USER=codesage
   POSTGRES_PASSWORD=change_me
   POSTGRES_DB=codesage_db

   # Backend
   SECRET_KEY=replace_with_a_random_secret
   ACCESS_TOKEN_EXPIRE_MINUTES=60

   # Ollama models
   OLLAMA_CODE_MODEL=qwen2.5-coder:7b
   OLLAMA_EMBED_MODEL=nomic-embed-text
   ```
3. Save the file.

### Step 4: Build and Launch All Services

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

To run everything in the background (detached mode) instead:
```bash
docker compose up --build -d
```

### Step 5: Pull the Required Ollama Models

Ollama starts automatically inside Docker, but the models need to be pulled once. You can either let the backend pull them dynamically in the background, or pull them manually:
```bash
docker compose exec ollama ollama pull qwen2.5-coder:7b
docker compose exec ollama ollama pull nomic-embed-text
```
> You can change the default code model in `.env` (e.g. to `deepseek-coder`), just make sure to pull the matching model name.

### Step 6: Run Database Migrations

Once the `postgres` and `backend` containers are up, apply the Alembic migrations:
```bash
docker compose exec backend alembic upgrade head
```

### Step 7: Access the Application

- **Frontend UI**: [http://localhost](http://localhost)
- **Backend Swagger Docs**: [http://localhost/docs](http://localhost/docs)
- **OpenAPI JSON**: [http://localhost/openapi.json](http://localhost/openapi.json)

### Step 8: Create Your Admin Account

1. Go to `http://localhost/register`.
2. Register a new user — **the first user created automatically becomes the admin**.
3. Log in at `http://localhost/login` using the credentials you just created.

### Step 9: Import a Repository and Run a Review

1. From the dashboard, add a new repository via **`POST /api/v1/repositories/`** (or through the UI) — this clones the repo on the backend.
2. Trigger a full review scan via **`POST /api/v1/reviews/{repo_id}`**, or upload a raw git diff to **`POST /api/v1/pull-requests/{repo_id}/review`** for inline PR review.
3. Open a RAG chat session on the repository via **`POST /api/v1/chat/sessions`** to ask questions about the codebase.

### Step 10: Stopping / Restarting the Stack

- Stop all services (keep data):
  ```bash
  docker compose down
  ```
- Stop and remove all data volumes (fresh start):
  ```bash
  docker compose down -v
  ```
- Restart after changes to code:
  ```bash
  docker compose up --build
  ```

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

---

## 📦 Creating a Repository and Uploading to GitHub

If you're starting from your local project folder and want to push it to GitHub for the first time, follow these steps.

### Step 1: Create a New Repository on GitHub

1. Go to [github.com](https://github.com) and log in.
2. Click the **+** icon in the top-right corner → **New repository**.
3. Enter a repository name, e.g. `codesageai`.
4. Choose **Public** or **Private**.
5. **Do not** initialize with a README, `.gitignore`, or license if you already have local files (to avoid merge conflicts) — leave those boxes unchecked.
6. Click **Create repository**. GitHub will show you a page with setup commands — keep it open.

### Step 2: Initialize Git in Your Local Project

From inside your `codesageai/` project folder:
```bash
cd codesageai
git init
```

### Step 3: Add a `.gitignore` (Recommended)

Create a `.gitignore` file to avoid committing secrets, dependencies, and build artifacts:
```bash
cat > .gitignore << 'EOF'
# Environment
.env

# Node
node_modules/
.next/

# Python
__pycache__/
*.pyc
.venv/
venv/

# Docker
*.log

# OS
.DS_Store
EOF
```

### Step 4: Stage and Commit Your Files

```bash
git add .
git commit -m "Initial commit: CodeSage AI project setup"
```

### Step 5: Connect Your Local Repo to GitHub

Copy the remote URL from your new GitHub repo page (HTTPS or SSH), then run:
```bash
git remote add origin https://github.com/<your-username>/codesageai.git
```
Replace `<your-username>` with your actual GitHub username.

### Step 6: Rename Default Branch to `main` (if needed)

```bash
git branch -M main
```

### Step 7: Push Your Code to GitHub

```bash
git push -u origin main
```
- If prompted, log in with your GitHub credentials or a [Personal Access Token](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens) (GitHub no longer accepts plain passwords over HTTPS for pushes).
- Alternatively, set up [SSH keys](https://docs.github.com/en/authentication/connecting-to-github-with-ssh) once so you don't need to authenticate on every push.

### Step 8: Verify

Refresh your repository page on GitHub — your files, including `docker-compose.yml`, `backend/`, and `frontend/`, should now appear there.

### Future Updates

Whenever you make changes locally, push them with:
```bash
git add .
git commit -m "Describe your changes here"
git push
```
