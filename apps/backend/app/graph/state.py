from typing import TypedDict, List, Optional
from datetime import datetime

class ProjectState(TypedDict):
    idea: str
    refined_idea: Optional[str]
    target_audience: Optional[str]
    key_risks: Optional[List[str]]
    suggested_improvements: Optional[List[str]]
    decisions: List[dict]
    architecture_proposal: Optional[dict]      # ← new
    critic_feedback: Optional[dict]            # ← new
    architecture_approved: bool        # ← new
    status: str
    timestamp: datetime