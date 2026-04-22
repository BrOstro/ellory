import asyncio
import io
import json
import logging
import os
import pathlib
import zipfile
from datetime import datetime, UTC
from typing import Literal, Union

# Absolute path to generated_projects/, sibling of apps/backend/
_PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
_DEFAULT_OUTPUT_DIR = str(_PROJECT_ROOT / "generated_projects")

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.graph.state import ProjectState
from .graph.builder import build_ellory_graph
from .db.service import save_project_run
from .db.engine import AsyncSessionLocal
from .db.models import Project, Decision, ArchitectureProposal, CriticReview, FullStackStrategy as FullStackStrategyModel, CodeGeneration, ImplementationPlan as ImplementationPlanModel, CodeReview as CodeReviewModel

_log_level = getattr(logging, os.getenv("ELLORY_LOG_LEVEL", "INFO").upper(), logging.INFO)
logging.basicConfig(
    level=_log_level,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
# Quiet noisy third-party loggers so agent output stays readable
for _noisy in ("httpx", "httpcore", "litellm", "openai", "anthropic", "LiteLLM"):
    logging.getLogger(_noisy).setLevel(logging.WARNING)

logger = logging.getLogger(__name__)
logger.info("Ellory backend starting (log_level=%s)", os.getenv("ELLORY_LOG_LEVEL", "INFO"))

app = FastAPI(title="Ellory")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


# --- Request schemas ---

class GenerateRequest(BaseModel):
    idea: str


# --- Response schemas ---

class ProjectSummary(BaseModel):
    id: int
    thread_id: str
    idea: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ProjectListResponse(BaseModel):
    projects: list[ProjectSummary]
    total: int


class DecisionItem(BaseModel):
    type: Literal["decision"] = "decision"
    id: int
    question: str
    participants: list | None
    options_considered: list | None
    tradeoffs: list | None
    final_decision: str | None
    reasoning: str | None
    follow_ups: list | None
    timestamp: datetime

    model_config = {"from_attributes": True}


class ArchitectureItem(BaseModel):
    type: Literal["architecture"] = "architecture"
    id: int
    overview: str | None
    tech_stack: list | dict | None
    components: list | None
    data_model_summary: str | None
    scalability_notes: str | None
    timestamp: datetime

    model_config = {"from_attributes": True}


class CriticReviewItem(BaseModel):
    type: Literal["critic_review"] = "critic_review"
    id: int
    approved: bool
    issues: list | None
    suggestions: list | None
    overall_score: int | None
    timestamp: datetime

    model_config = {"from_attributes": True}


class FullStackStrategyItem(BaseModel):
    type: Literal["full_stack_strategy"] = "full_stack_strategy"
    id: int
    frontend: str | None
    backend: str | None
    database: str | None
    reasoning: str | None
    key_advantages: list | None
    potential_drawbacks: list | None
    recommended_for_this_project: str | None
    timestamp: datetime

    model_config = {"from_attributes": True}


class ImplementationPlanItem(BaseModel):
    type: Literal["implementation_plan"] = "implementation_plan"
    id: int
    phases: list | None
    total_files_estimate: int | None
    setup_instructions: str | None
    next_steps: list | None
    timestamp: datetime

    model_config = {"from_attributes": True}


class CodeReviewItem(BaseModel):
    type: Literal["code_review"] = "code_review"
    id: int
    approved: bool
    issues: list | None
    suggestions: list | None
    overall_score: int | None
    timestamp: datetime

    model_config = {"from_attributes": True}


class CodeGenerationSummary(BaseModel):
    file_count: int
    project_structure: list[str]
    setup_instructions: str
    next_steps: list[str]


class GenerateResponse(BaseModel):
    thread_id: str
    project_id: int
    status: str
    refined_idea: str | None
    target_audience: str | None
    full_stack_strategy: dict | None
    architecture_approved: bool
    code_generation: CodeGenerationSummary | None
    code_approved: bool | None


class ProjectDetail(BaseModel):
    id: int
    thread_id: str
    idea: str
    refined_idea: str | None
    target_audience: str | None
    status: str
    created_at: datetime
    updated_at: datetime
    code_file_count: int | None
    timeline: list[Union[DecisionItem, ArchitectureItem, CriticReviewItem, FullStackStrategyItem, ImplementationPlanItem, CodeReviewItem]]


# --- Routes ---

@app.post("/generate", response_model=GenerateResponse)
async def generate_project(request: GenerateRequest):
    """Main endpoint"""
    logger.info("Request received — idea=%r", request.idea[:80])

    thread_id = f"project_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}"

    graph = await build_ellory_graph()

    initial_state: ProjectState = {
        "idea": request.idea,
        "refined_idea": None,
        "target_audience": None,
        "key_risks": None,
        "suggested_improvements": None,
        "scope_recommendation": None,
        "decisions": [],
        "architecture_proposals": [],
        "critic_feedbacks": [],
        "architecture_approved": False,
        "status": "starting",
        "revision_count": 0,
        "timestamp": datetime.now(UTC),
        "tech_landscape": None,
        "full_stack_strategy": None,
        "implementation_plan": None,
        "code_generation": None,
        "consistency_issues": None,
        "code_review": None,
        "code_approved": False,
        "code_revision_count": 0,
    }

    result = await graph.ainvoke(
        initial_state,
        config={"configurable": {"thread_id": thread_id}}
    )

    async with AsyncSessionLocal() as db:
        project_id = await save_project_run(db, thread_id, result)

    code_gen = result.get("code_generation")
    code_summary = None
    if code_gen:
        key_files = code_gen.get("key_files", [])
        code_summary = CodeGenerationSummary(
            file_count=len(key_files),
            project_structure=code_gen.get("project_structure", []),
            setup_instructions=code_gen.get("setup_instructions", ""),
            next_steps=code_gen.get("next_steps", []),
        )

    logger.info("Request complete — thread_id=%r project_id=%d status=%r files=%d",
                thread_id, project_id, result.get("status"), len(code_gen.get("key_files", [])) if code_gen else 0)

    return GenerateResponse(
        thread_id=thread_id,
        project_id=project_id,
        status=result.get("status"),
        refined_idea=result.get("refined_idea"),
        target_audience=result.get("target_audience"),
        full_stack_strategy=result.get("full_stack_strategy"),
        architecture_approved=result.get("architecture_approved", False),
        code_generation=code_summary,
        code_approved=result.get("code_approved"),
    )


@app.get("/projects", response_model=ProjectListResponse)
async def list_projects():
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Project).order_by(Project.created_at.desc()))
        projects = result.scalars().all()
    return ProjectListResponse(projects=projects, total=len(projects))


@app.get("/projects/{project_id}", response_model=ProjectDetail)
async def get_project(project_id: int):
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Project)
            .where(Project.id == project_id)
            .options(
                selectinload(Project.decisions),
                selectinload(Project.architecture_proposals),
                selectinload(Project.critic_reviews),
                selectinload(Project.full_stack_strategies),
                selectinload(Project.implementation_plans),
                selectinload(Project.code_generations),
                selectinload(Project.code_reviews),
            )
        )
        project = result.scalar_one_or_none()

    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    timeline: list[Union[DecisionItem, ArchitectureItem, CriticReviewItem, FullStackStrategyItem, ImplementationPlanItem, CodeReviewItem]] = []
    for d in project.decisions:
        timeline.append(DecisionItem.model_validate(d))
    for a in project.architecture_proposals:
        timeline.append(ArchitectureItem.model_validate(a))
    for c in project.critic_reviews:
        timeline.append(CriticReviewItem.model_validate(c))
    for s in project.full_stack_strategies:
        timeline.append(FullStackStrategyItem.model_validate(s))
    for p in project.implementation_plans:
        timeline.append(ImplementationPlanItem.model_validate(p))
    for r in project.code_reviews:
        timeline.append(CodeReviewItem.model_validate(r))
    timeline.sort(key=lambda item: item.timestamp)

    code_file_count = project.code_generations[-1].file_count if project.code_generations else None

    return ProjectDetail(
        id=project.id,
        thread_id=project.thread_id,
        idea=project.idea,
        refined_idea=project.refined_idea,
        target_audience=project.target_audience,
        status=project.status,
        created_at=project.created_at,
        updated_at=project.updated_at,
        code_file_count=code_file_count,
        timeline=timeline,
    )


@app.get("/projects/{project_id}/code/download")
async def download_project_code(project_id: int):
    """Download the generated project as a zip file"""
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Project).where(Project.id == project_id))
        project = result.scalar_one_or_none()

    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    output_dir = os.path.join(
        os.getenv("GENERATED_PROJECTS_DIR", _DEFAULT_OUTPUT_DIR),
        project.thread_id,
    )

    if not os.path.isdir(output_dir):
        raise HTTPException(status_code=404, detail="No generated code found for this project")

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(output_dir):
            for fname in files:
                abs_path = os.path.join(root, fname)
                arc_path = os.path.relpath(abs_path, output_dir)
                zf.write(abs_path, arc_path)

    buffer.seek(0)

    slug = project.idea[:40].strip().replace(" ", "_").lower()
    filename = f"ellory_{slug}.zip"

    return StreamingResponse(
        buffer,
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


def _json_default(obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Not serializable: {type(obj)}")


def _node_to_sse_event(node_name: str, state_update: dict) -> dict | None:
    match node_name:
        case "tech_radar":
            return {"type": "status", "node": node_name, "message": "Tech landscape loaded"}
        case "ceo_refine":
            return {
                "type": "refinement",
                "node": node_name,
                "refined_idea": state_update.get("refined_idea"),
                "target_audience": state_update.get("target_audience"),
                "key_risks": state_update.get("key_risks", []),
            }
        case "decision_engine":
            decisions = state_update.get("decisions", [])
            if not decisions:
                return None
            return {"type": "decision", "node": node_name, "data": decisions[-1]}
        case "full_stack_strategy":
            return {
                "type": "full_stack_strategy",
                "node": node_name,
                "data": state_update.get("full_stack_strategy", {}),
            }
        case "architect_propose":
            proposals = state_update.get("architecture_proposals", [])
            if not proposals:
                return None
            return {
                "type": "architecture",
                "node": node_name,
                "data": proposals[-1],
                "revision": state_update.get("revision_count", 1),
            }
        case "critic_review":
            feedbacks = state_update.get("critic_feedbacks", [])
            if not feedbacks:
                return None
            return {
                "type": "critic_review",
                "node": node_name,
                "data": feedbacks[-1],
                "approved": state_update.get("architecture_approved", False),
            }
        case "implementation_planner":
            return {
                "type": "implementation_plan",
                "node": node_name,
                "data": state_update.get("implementation_plan", {}),
            }
        case "generate_code":
            code_gen = state_update.get("code_generation", {})
            return {
                "type": "code_generation",
                "node": node_name,
                "file_count": len(code_gen.get("key_files", [])),
                "revision": state_update.get("code_revision_count", 1),
            }
        case "consistency_fixer":
            issues = state_update.get("consistency_issues", [])
            return {
                "type": "consistency_fix",
                "node": node_name,
                "issues_count": len(issues),
                "issues": issues[:5],
            }
        case "code_reviewer":
            return {
                "type": "code_review",
                "node": node_name,
                "data": state_update.get("code_review", {}),
                "approved": state_update.get("code_approved", False),
            }
        case _:
            return None


@app.post("/generate/stream")
async def generate_project_stream(request: GenerateRequest):
    """SSE endpoint — streams timeline events as each agent node completes.

    The graph runs in a background task. Events are queued and consumed with a
    15-second timeout; if no event arrives in that window a keepalive comment is
    emitted so proxies and browsers don't drop the connection during long LLM calls.
    """
    thread_id = f"project_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}"
    logger.info("Stream request — thread_id=%r idea=%r", thread_id, request.idea[:80])

    async def event_stream():
        graph = await build_ellory_graph()

        initial_state: ProjectState = {
            "idea": request.idea,
            "refined_idea": None,
            "target_audience": None,
            "key_risks": None,
            "suggested_improvements": None,
            "scope_recommendation": None,
            "decisions": [],
            "architecture_proposals": [],
            "critic_feedbacks": [],
            "architecture_approved": False,
            "status": "starting",
            "revision_count": 0,
            "timestamp": datetime.now(UTC),
            "tech_landscape": None,
            "full_stack_strategy": None,
            "implementation_plan": None,
            "code_generation": None,
            "consistency_issues": None,
            "code_review": None,
            "code_approved": False,
            "code_revision_count": 0,
        }

        config = {"configurable": {"thread_id": thread_id}}
        queue: asyncio.Queue = asyncio.Queue()

        async def run_graph():
            try:
                async for chunk in graph.astream(initial_state, config=config, stream_mode=["updates", "custom"]):
                    await queue.put(("event", chunk))
                await queue.put(("done", None))
            except Exception as exc:
                await queue.put(("error", exc))

        task = asyncio.create_task(run_graph())

        try:
            while True:
                try:
                    kind, payload = await asyncio.wait_for(queue.get(), timeout=8.0)
                except asyncio.TimeoutError:
                    # No event in 8 s — send an SSE comment to keep the connection alive
                    yield ": keepalive\n\n"
                    continue

                if kind == "event":
                    mode, data = payload
                    if mode == "updates":
                        for node_name, state_update in data.items():
                            event = _node_to_sse_event(node_name, state_update)
                            if event:
                                yield f"data: {json.dumps(event, default=_json_default)}\n\n"
                    elif mode == "custom":
                        # Per-phase progress events emitted via get_stream_writer() inside nodes
                        if isinstance(data, dict) and data.get("type") == "phase_complete":
                            yield f"data: {json.dumps(data, default=_json_default)}\n\n"
                elif kind == "done":
                    break
                elif kind == "error":
                    exc = payload
                    logger.exception("Stream pipeline error — thread_id=%r", thread_id, exc_info=exc)
                    yield f"data: {json.dumps({'type': 'error', 'message': str(exc)})}\n\n"
                    return
        finally:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass

        snapshot = await graph.aget_state(config)
        final_state = snapshot.values
        async with AsyncSessionLocal() as db:
            project_id = await save_project_run(db, thread_id, final_state)

        # Write generated files to disk
        code_gen = final_state.get("code_generation")
        if not code_gen:
            logger.warning("Stream complete but code_generation is None — skipping file write (thread_id=%r)", thread_id)
        else:
            output_dir = os.path.join(
                os.getenv("GENERATED_PROJECTS_DIR", _DEFAULT_OUTPUT_DIR),
                thread_id,
            )
            try:
                os.makedirs(output_dir, exist_ok=True)
                written = 0
                for f in code_gen.get("key_files", []):
                    file_path = os.path.join(output_dir, f["path"])
                    parent = os.path.dirname(file_path)
                    if parent:
                        os.makedirs(parent, exist_ok=True)
                    with open(file_path, "w", encoding="utf-8") as fh:
                        fh.write(f["content"])
                    written += 1
                setup = code_gen.get("setup_instructions", "")
                next_steps_lines = "\n".join(f"- {s}" for s in code_gen.get("next_steps", []))
                with open(os.path.join(output_dir, "SETUP.md"), "w", encoding="utf-8") as fh:
                    fh.write(f"# Setup Instructions\n\n{setup}\n\n## Next Steps\n\n{next_steps_lines}")
                logger.info("Files written to disk — dir=%r count=%d", output_dir, written)
            except Exception:
                logger.exception("Failed to write files to disk — dir=%r", output_dir)

        logger.info("Stream complete — thread_id=%r project_id=%d", thread_id, project_id)
        yield f"data: {json.dumps({'type': 'done', 'project_id': project_id, 'thread_id': thread_id})}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
