# Ellory

An autonomous AI engineering organization that takes a raw product idea and produces architecture decisions, technology choices, and iterative design critique — all powered by a multi-agent LangGraph pipeline.

Submit an idea. Ellory's agents debate it, decide on a full-stack strategy, propose an architecture, and run the critic/architect loop until the design is approved or max revisions are reached.

> Real teams don't just talk. They leave artifacts.

---

## How it works

```
Tech Radar → CEO → Full Stack Strategy → Decision Engine → Architect ⇄ Critic
```

| Agent | Role |
|---|---|
| **Tech Radar** | Fetches the current technology landscape to ground all agents in up-to-date versions |
| **CEO** | Refines the raw idea into a scoped product brief with target audience and key risks |
| **Full Stack Strategy** | Picks the optimal frontend / backend / database combination for the project |
| **Decision Engine** | Makes the single most important remaining architectural decision |
| **Architect** | Proposes a production-grade system architecture |
| **Critic** | Brutally reviews the proposal (score ≥ 9 required to approve); sends issues back to Architect if rejected |

The Architect/Critic loop runs up to 3 revisions. On each pass the Architect receives the full history of prior proposals and critic feedback, forcing concrete changes rather than repeated output.

All artifacts — decisions, architecture proposals, critic reviews, and the full stack strategy — are persisted to PostgreSQL and surfaced in the timeline UI.

---

## Monorepo structure

This is a [Turborepo](https://turbo.build) monorepo managed with [pnpm workspaces](https://pnpm.io/workspaces).

```
ellory/
├── apps/
│   ├── frontend/        # Next.js 16 app — project list and timeline UI (port 3000)
│   ├── backend/         # FastAPI + LangGraph agent pipeline (port 8000)
│   └── docs/            # Next.js docs app (port 3001)
├── packages/            # Shared ESLint config, TypeScript config, UI components
├── turbo.json
└── docker-compose.yml   # PostgreSQL + pgAdmin
```

---

## Prerequisites

- **Node.js** ≥ 18 and **pnpm** 9
- **Python** ≥ 3.14 and [uv](https://docs.astral.sh/uv/)
- **Docker** (for PostgreSQL)
- An LLM API key — OpenAI by default, but any [LiteLLM-compatible](https://docs.litellm.ai/docs/providers) provider works

---

## Getting started

### 1. Start the database

```bash
docker compose up -d
```

Starts PostgreSQL on port `5432` and pgAdmin at [http://localhost:8080](http://localhost:8080).
pgAdmin login: `admin@ellory.local` / `admin`.

### 2. Configure environment variables

Create `apps/backend/.env`:

```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/ellory

# Model — defaults to gpt-4o-mini. Any LiteLLM-compatible provider works:
# ELLORY_MODEL=gpt-4o
# ELLORY_MODEL=anthropic/claude-sonnet-4-6
# ELLORY_MODEL=groq/llama-3.3-70b-versatile
ELLORY_MODEL=gpt-4o-mini

# API key for whichever provider you chose
OPENAI_API_KEY=sk-...
```

### 3. Run database migrations

```bash
cd apps/backend
uv run alembic upgrade head
```

### 4. Install frontend dependencies

```bash
pnpm install
```

### 5. Start everything

From the repo root, start the frontend (and docs) via Turborepo:

```bash
pnpm dev
```

Start the backend separately:

```bash
cd apps/backend
uv run uvicorn app.main:app --reload --port 8000
```

Open [http://localhost:3000](http://localhost:3000) and describe an idea to kick off the pipeline.

---

## Scripts

All commands run from the **repo root** via Turborepo unless noted.

| Command | What it does |
|---|---|
| `pnpm dev` | Starts all JS apps in watch mode (frontend :3000, docs :3001) |
| `pnpm build` | Builds all apps |
| `pnpm lint` | Lints all apps |
| `pnpm check-types` | Type-checks all apps |
| `pnpm format` | Formats all `*.ts`, `*.tsx`, and `*.md` files with Prettier |

**Backend** — run from `apps/backend`:

| Command | What it does |
|---|---|
| `uv run uvicorn app.main:app --reload --port 8000` | Start the API server with hot reload |
| `uv run alembic upgrade head` | Apply all pending migrations |
| `uv run alembic revision --autogenerate -m "description"` | Generate a new migration from model changes |
| `uv run alembic downgrade -1` | Roll back the last migration |

---

## API

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/generate` | Submit an idea and run the full agent pipeline |
| `GET` | `/projects` | List all projects |
| `GET` | `/projects/{id}` | Get a project with its full timeline |

`POST /generate` body:
```json
{ "idea": "An app that helps roommates split bills fairly" }
```

The call is synchronous and takes 30–90 seconds depending on the model and number of critic revisions. On completion it returns a `project_id` for direct navigation to the timeline.

---

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 16, React 19, Tailwind CSS v4, shadcn/ui |
| Backend | FastAPI, LangGraph, LiteLLM, SQLAlchemy (async), Alembic |
| Database | PostgreSQL 18 |
| Monorepo | Turborepo, pnpm workspaces |
| LLM routing | LiteLLM — supports OpenAI, Anthropic, Groq, Gemini, and more |
