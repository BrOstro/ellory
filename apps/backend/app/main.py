import logging
from datetime import datetime, UTC
from typing import Literal, Union

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.graph.state import ProjectState
from .graph.builder import build_ellory_graph
from .db.service import save_project_run
from .db.engine import AsyncSessionLocal
from .db.models import Project, Decision, ArchitectureProposal, CriticReview, FullStackStrategy as FullStackStrategyModel

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)
logger.info("🚀 Ellory backend starting...")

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


class ProjectDetail(BaseModel):
    id: int
    thread_id: str
    idea: str
    refined_idea: str | None
    target_audience: str | None
    status: str
    created_at: datetime
    updated_at: datetime
    timeline: list[Union[DecisionItem, ArchitectureItem, CriticReviewItem, FullStackStrategyItem]]


# --- Routes ---

@app.post("/generate")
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
        "decisions": [],
        "architecture_proposals": [],
        "critic_feedbacks": [],
        "architecture_approved": False,
        "status": "starting",
        "revision_count": 0,
        "timestamp": datetime.now(UTC),
        "tech_landscape": None,
        "full_stack_strategy": None
    }

    result = await graph.ainvoke(
        initial_state,
        config={"configurable": {"thread_id": thread_id}}
    )

    async with AsyncSessionLocal() as db:
        project_id = await save_project_run(db, thread_id, result)

    logger.info("Request complete — thread_id=%r project_id=%d status=%r decisions=%d", thread_id, project_id, result.get("status"), len(result.get("decisions", [])))
    return {"thread_id": thread_id, "project_id": project_id, **result}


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
            )
        )
        project = result.scalar_one_or_none()

    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    timeline: list[Union[DecisionItem, ArchitectureItem, CriticReviewItem, FullStackStrategyItem]] = []
    for d in project.decisions:
        timeline.append(DecisionItem.model_validate(d))
    for a in project.architecture_proposals:
        timeline.append(ArchitectureItem.model_validate(a))
    for c in project.critic_reviews:
        timeline.append(CriticReviewItem.model_validate(c))
    for s in project.full_stack_strategies:
        timeline.append(FullStackStrategyItem.model_validate(s))
    timeline.sort(key=lambda item: item.timestamp)

    return ProjectDetail(
        id=project.id,
        thread_id=project.thread_id,
        idea=project.idea,
        refined_idea=project.refined_idea,
        target_audience=project.target_audience,
        status=project.status,
        created_at=project.created_at,
        updated_at=project.updated_at,
        timeline=timeline,
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
