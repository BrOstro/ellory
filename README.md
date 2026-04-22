# Ellory

Ellory is an autonomous AI engineering organization. You give it a raw product idea; it debates, decides, designs, codes, and critiques — returning a production-grade architecture decision record and a full generated codebase as a ZIP.

The system is built on a **LangGraph multi-agent pipeline** that mirrors how a real engineering team operates: a CEO refines the idea, a decision engine makes key strategic calls, a full-stack strategist picks the tech stack, an architect designs the system, a critic tears it apart, a planner phases the build, a code generator produces the files, and a final reviewer checks whether it would actually compile and start.

> Real teams don't just talk. They leave artifacts.

---

## Purpose

Most AI coding tools generate snippets. Ellory generates reasoning. The goal is to produce the artifacts that precede code — the decisions, trade-offs, and architecture that make a codebase coherent — and then generate the code grounded in those decisions.

The Architect/Critic loop enforces quality. A critic score of ≥ 9/10 is required to exit architecture review. A code score of ≥ 8/10 is required to exit code review. Agents see the full history of prior proposals and feedback on each revision, so they must concretely improve rather than repeat.

---

## Pipeline

```
Tech Radar → CEO → Decision Engine (×3) → Full Stack Strategy
                                                    ↓
                              Architect ⇄ Critic (up to 3 revisions)
                                                    ↓
                              Implementation Planner → Code Generator
                                                              ↓
                                          Consistency Fixer → Code Reviewer
```

---

## Agents

### Tech Radar
Fetches the current technology landscape — framework versions, ecosystem status — before any other agent runs. This grounds all downstream agents in up-to-date choices rather than stale training data.

**Why:** Without grounding, agents default to whatever stack was most common in training data. Tech Radar gives them a concrete signal about what is current and production-ready today.

---

### CEO
Takes the raw idea and challenges it. Identifies who this is actually for, what the real risks are, what should be cut from scope, and what the refined product brief looks like.

**Output:** refined idea, target audience, key risks, suggested improvements, scope recommendation.

**Why:** Unconstrained ideas produce bloated architectures. The CEO is the first pressure-test — it forces the idea into something scoped and defensible before any technical decisions are made.

---

### Decision Engine (runs 3×)
On each pass, identifies the single most important strategic or technical decision that has not yet been made. Considers both prior decisions (accumulated across the loop) and the refined brief.

Typical decisions: monolith vs. microservices, sync vs. async communication, auth strategy, data persistence approach, offline/online requirements, MVP scope boundaries.

**Output per pass:** question, options considered, trade-offs, final decision, reasoning, follow-up questions.

**Why:** Three sequential decisions, each informed by the previous ones, force the system to reason about architecture before any design is drawn. Real engineers make these calls in discovery — Ellory makes them explicit and auditable.

---

### Full Stack Strategy
Given all three decisions, the refined brief, and the tech landscape, picks the optimal frontend / backend / database combination. Evaluates options (Next.js, React Native, Vue/Nuxt, FastAPI, Node.js/Express, Supabase, PostgreSQL, MongoDB, etc.) against the specific project requirements.

**Output:** frontend, backend, database, reasoning, key advantages, potential drawbacks.

**Why:** Architecture proposals are only coherent when the stack is locked first. This node makes the stack a decision artifact — documented with reasoning — not an implicit assumption.

---

### Architect (up to 3 revisions)
Designs a production-grade system architecture for the chosen stack. On revision passes, receives the full history of prior proposals and all critic feedback, with an explicit instruction to address every raised issue. Cannot repeat a prior proposal.

**Output:** system overview, tech stack breakdown, component list, data model summary, scalability notes.

**Why:** Architecture without a feedback loop produces first-draft thinking. Forcing the Architect to see its prior proposals alongside the critic's specific objections produces convergent, improved designs.

---

### Critic
Brutally reviews the architecture proposal. Only approves if score ≥ 9 AND the design addresses major risks (privacy, offline behavior, accuracy, simplicity, vendor lock-in). Uses the original brief's key risks as the review benchmark.

**Output:** approved (bool), issues list, suggestions list, overall score (1–10).

**Why:** A critic with a low approval threshold is useless. The ≥ 9 bar means the Critic is incentivized to find real problems. Most proposals fail the first review — the loop is the point.

---

### Implementation Planner
Takes the approved architecture and breaks it into ordered build phases. The first phase is always a **Dependency Manifest** (all package files, config files, environment examples). The second phase is always **Data Models & Types** (all class/interface/enum definitions with canonical names). Subsequent phases build outward: core services → API/backend → UI/frontend → integration.

**Output:** ordered phases, each with a goal and a list of precise file paths; total file estimate; setup instructions.

**Why:** Code generation without a plan produces inconsistent output — imports that reference files not yet generated, types that get renamed mid-generation. Locking dependencies in Phase 1 and types in Phase 2 gives every later phase a stable foundation to reference.

---

### Code Generator
Walks through each phase, generating files one at a time. Each file is generated with full context of already-created files, pending files in the current phase, and a symbol registry that tracks all types, providers, and dependencies seen so far.

On revision passes (triggered by code review failure), receives the prior review's issues and suggestions and must address them.

**Output:** complete file list with paths and contents, project structure, setup instructions, next steps.

**Why:** Batch-generating all files in one prompt hits token limits and produces incoherent cross-file references. File-by-file generation with a growing context window produces imports that resolve and interfaces that match their implementations.

---

### Consistency Fixer
Cross-references all generated files to find compilation blockers: broken import paths (references to files that don't exist), type or class name mismatches, external packages used but absent from the manifest, providers or services referenced but never defined.

**Output:** list of issues found, new files to add, patched files to replace in the existing output.

**Why:** Even careful file-by-file generation produces import drift. The Consistency Fixer is a dedicated pass that treats the full file list as a static analysis target — catching errors a code reviewer would catch before any human runs the code.

---

### Code Reviewer
Reviews the full generated codebase (manifest contents, import summary across all files) for missing entry points, stack-specific boilerplate, security issues, and startup blockers. Only approves if score ≥ 8.

**Output:** approved (bool), issues list, suggestions list, overall score (1–10).

**Why:** Closing the loop on code quality. The ≥ 8 bar means the output should be runnable — not perfect, but not broken.

---

## Graph Wiring

The LangGraph `StateGraph` is compiled with these edges and conditional routers:

```
START → tech_radar → ceo_refine → decision_engine
                                        ↓
                         [should_continue_decisions]
                         if len(decisions) < 3 → decision_engine (loop)
                         else → full_stack_strategy
                                        ↓
                              full_stack_strategy → architect_propose → critic_review
                                                                            ↓
                                                        [should_generate_code]
                                                        if approved OR revisions ≥ 3 → implementation_planner
                                                        else → architect_propose (loop)
                                                                            ↓
                                             implementation_planner → code_generator → consistency_fixer → code_reviewer
                                                                                                               ↓
                                                                              [code_review_router]
                                                                              if approved OR revisions ≥ 2 → END
                                                                              else → code_generator (loop)
```

State is checkpointed to PostgreSQL after every node via LangGraph's `AsyncPostgresSaver`. Each run is assigned a `thread_id` that links the LangGraph checkpoint to the project record in the application database.

---

## State

All agents share a single `ProjectState` TypedDict that flows through the graph:

| Field | Type | Set by |
|---|---|---|
| `idea` | str | Input |
| `tech_landscape` | str | Tech Radar |
| `refined_idea` | str | CEO |
| `target_audience` | str | CEO |
| `key_risks` | list[str] | CEO |
| `suggested_improvements` | list[str] | CEO |
| `scope_recommendation` | str | CEO |
| `decisions` | list[dict] | Decision Engine (accumulated) |
| `full_stack_strategy` | dict | Full Stack Strategy |
| `revision_count` | int | Architect (loop counter) |
| `architecture_proposals` | list[dict] | Architect (accumulated) |
| `critic_feedbacks` | list[dict] | Critic (accumulated) |
| `architecture_approved` | bool | Critic |
| `implementation_plan` | dict | Implementation Planner |
| `code_revision_count` | int | Code Generator (loop counter) |
| `code_generation` | dict | Code Generator |
| `consistency_issues` | list[str] | Consistency Fixer |
| `code_review` | dict | Code Reviewer |
| `code_approved` | bool | Code Reviewer |
| `status` | str | Updated by each node |

---

## Database Schema

PostgreSQL, managed via SQLAlchemy + Alembic. All tables use UUID primary keys.

### `projects`
| Column | Type | Notes |
|---|---|---|
| `id` | UUID | Primary key |
| `thread_id` | UUID | Unique; links to LangGraph checkpoint |
| `idea` | TEXT | Original user input |
| `refined_idea` | TEXT | CEO output |
| `target_audience` | TEXT | CEO output |
| `status` | TEXT | Current pipeline status |
| `created_at` | TIMESTAMP | |
| `updated_at` | TIMESTAMP | |

### `decisions`
| Column | Type | Notes |
|---|---|---|
| `id` | UUID | Primary key |
| `project_id` | UUID | FK → projects |
| `question` | TEXT | Decision question |
| `participants` | TEXT | (reserved) |
| `options_considered` | TEXT | Options evaluated |
| `tradeoffs` | TEXT | Trade-off analysis |
| `final_decision` | TEXT | Decision made |
| `reasoning` | TEXT | Justification |
| `follow_ups` | TEXT | Follow-up questions surfaced |
| `timestamp` | TIMESTAMP | |

### `architecture_proposals`
| Column | Type | Notes |
|---|---|---|
| `id` | UUID | Primary key |
| `project_id` | UUID | FK → projects |
| `overview` | TEXT | System overview |
| `tech_stack` | JSONB | Stack breakdown by layer |
| `components` | JSONB | Component list |
| `data_model_summary` | TEXT | Entity / relationship summary |
| `scalability_notes` | TEXT | Scaling considerations |
| `timestamp` | TIMESTAMP | |

### `critic_reviews`
| Column | Type | Notes |
|---|---|---|
| `id` | UUID | Primary key |
| `project_id` | UUID | FK → projects |
| `approved` | BOOLEAN | |
| `issues` | JSONB | List of raised issues |
| `suggestions` | JSONB | List of suggestions |
| `overall_score` | INTEGER | 1–10 |
| `timestamp` | TIMESTAMP | |

### `full_stack_strategies`
| Column | Type | Notes |
|---|---|---|
| `id` | UUID | Primary key |
| `project_id` | UUID | FK → projects |
| `frontend` | TEXT | Chosen frontend framework |
| `backend` | TEXT | Chosen backend framework |
| `database` | TEXT | Chosen database |
| `reasoning` | TEXT | Why this combination |
| `key_advantages` | TEXT | Advantages for this project |
| `potential_drawbacks` | TEXT | Known trade-offs |
| `timestamp` | TIMESTAMP | |

### `implementation_plans`
| Column | Type | Notes |
|---|---|---|
| `id` | UUID | Primary key |
| `project_id` | UUID | FK → projects |
| `phases` | JSONB | Ordered phase summaries |
| `total_files_estimate` | INTEGER | |
| `setup_instructions` | TEXT | |
| `next_steps` | TEXT | |
| `timestamp` | TIMESTAMP | |

### `code_generations`
| Column | Type | Notes |
|---|---|---|
| `id` | UUID | Primary key |
| `project_id` | UUID | FK → projects |
| `project_structure` | JSONB | List of all generated file paths |
| `setup_instructions` | TEXT | |
| `next_steps` | TEXT | |
| `file_count` | INTEGER | |
| `timestamp` | TIMESTAMP | |

### `code_reviews`
| Column | Type | Notes |
|---|---|---|
| `id` | UUID | Primary key |
| `project_id` | UUID | FK → projects |
| `approved` | BOOLEAN | |
| `issues` | JSONB | |
| `suggestions` | JSONB | |
| `overall_score` | INTEGER | 1–10 |
| `timestamp` | TIMESTAMP | |

> Generated file contents (path + full source) are not stored in the application DB — they live in the LangGraph checkpoint (PostgreSQL, keyed by `thread_id`). The `/projects/{id}/code/download` endpoint reads state directly from the checkpointer and zips it.

---

## API

| Method | Path | Description |
|---|---|---|
| `POST` | `/generate` | Run the full pipeline synchronously (30–90 s) |
| `POST` | `/generate/stream` | Run the pipeline and stream SSE events as each node completes |
| `GET` | `/projects` | List all projects |
| `GET` | `/projects/{id}` | Fetch full project with timeline |
| `GET` | `/projects/{id}/code/download` | Download generated codebase as a ZIP |

**POST /generate** request body:
```json
{ "idea": "An app that helps roommates split bills fairly" }
```

**SSE event types** (from `/generate/stream`):

| Event | Emitted when |
|---|---|
| `status` | Any node starts or completes |
| `refinement` | CEO finishes |
| `decision` | Each Decision Engine pass completes |
| `full_stack_strategy` | Stack is chosen |
| `architecture` | Architect produces a proposal |
| `critic_review` | Critic completes a review |
| `implementation_plan` | Planner finishes |
| `code_generation` | Code Generator finishes |
| `consistency_fix` | Consistency Fixer finishes |
| `code_review` | Code Reviewer finishes |
| `done` | Pipeline complete — includes `project_id` |
| `error` | Pipeline failed |

---

## Monorepo Structure

```
ellory/
├── apps/
│   ├── frontend/            # Next.js 16 app — live generation UI + project timeline (port 3000)
│   │   ├── app/
│   │   │   ├── page.tsx               # Project list + idea submission
│   │   │   ├── generate/page.tsx      # Live streaming generation view
│   │   │   ├── projects/[id]/page.tsx # Project detail + timeline
│   │   │   ├── api/generate/stream/   # SSE proxy → backend
│   │   │   └── api/projects/[id]/code/download/  # ZIP proxy → backend
│   │   └── app/lib/
│   │       ├── api.ts       # Typed API client
│   │       └── types.ts     # TypeScript types for all API responses
│   ├── backend/             # FastAPI + LangGraph pipeline (port 8000)
│   │   ├── app/
│   │   │   ├── main.py              # FastAPI app, endpoints, SSE streaming
│   │   │   ├── graph/
│   │   │   │   ├── builder.py       # LangGraph graph definition and compilation
│   │   │   │   ├── nodes.py         # All 10 agent node implementations
│   │   │   │   └── state.py         # ProjectState TypedDict
│   │   │   ├── core/
│   │   │   │   ├── llm.py           # LiteLLM wrapper, structured_completion()
│   │   │   │   └── schemas.py       # Pydantic output models for each agent
│   │   │   ├── db/
│   │   │   │   ├── models.py        # SQLAlchemy ORM models
│   │   │   │   └── service.py       # DB read/write functions
│   │   │   └── tools/
│   │   │       └── tech_radar.py    # Tech landscape fetcher
│   │   └── migrations/      # Alembic migration history
│   └── docs/                # Next.js docs app (port 3001)
├── packages/                # Shared ESLint config, TS config, UI components
├── turbo.json
└── docker-compose.yml       # PostgreSQL + pgAdmin
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 16, React 19, Tailwind CSS v4, shadcn/ui |
| Backend | FastAPI, LangGraph, LiteLLM, SQLAlchemy (async), Alembic |
| Database | PostgreSQL 18 |
| Monorepo | Turborepo, pnpm workspaces |
| LLM routing | LiteLLM — supports OpenAI, Anthropic, Groq, Gemini, and more |

---

## Prerequisites

- **Node.js** ≥ 18 and **pnpm** 9
- **Python** ≥ 3.14 and [uv](https://docs.astral.sh/uv/)
- **Docker** (for PostgreSQL)
- An LLM API key — OpenAI by default, but any [LiteLLM-compatible](https://docs.litellm.ai/docs/providers) provider works

---

## Getting Started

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

# Optional: use a stronger model for the code generation nodes only
# ELLORY_CODING_MODEL=gpt-4o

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

From the repo root:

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

All commands from the **repo root** via Turborepo unless noted.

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
