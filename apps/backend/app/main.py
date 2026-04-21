import logging
from datetime import datetime, UTC

from fastapi import FastAPI
from pydantic import BaseModel

from app.graph.state import ProjectState
from .graph.builder import build_ellory_graph

from .db.service import save_project_run
from .db.engine import AsyncSessionLocal

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)
logger.info("🚀 Ellory backend starting...")

app = FastAPI(title="Ellory")

class GenerateRequest(BaseModel):
    idea: str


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
    }

    result = await graph.ainvoke(
        initial_state,
        config={"configurable": {"thread_id": thread_id}}
    )

    async with AsyncSessionLocal() as db:
        await save_project_run(db, thread_id, result)

    logger.info("Request complete — thread_id=%r status=%r decisions=%d", thread_id, result.get("status"), len(result.get("decisions", [])))
    return {"thread_id": thread_id, **result}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)