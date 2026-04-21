import logging
from datetime import datetime

from fastapi import FastAPI
from pydantic import BaseModel

from app.graph.state import ProjectState
from .graph.builder import build_ellory_graph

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

    graph = await build_ellory_graph()

    initial_state: ProjectState = {
        "idea": request.idea,
        "refined_idea": None,
        "target_audience": None,
        "key_risks": None,
        "suggested_improvements": None,
        "scope_recommendation": None,
        "decisions": [],
        "architecture": None,
        "status": "starting",
        "revision_count": 0,
        "timestamp": datetime.utcnow()
    }

    result = await graph.ainvoke(
        initial_state,
        config={"configurable": {"thread_id": "test-1"}}
    )

    logger.info("Request complete — status=%r decisions=%d", result.get("status"), len(result.get("decisions", [])))
    return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)