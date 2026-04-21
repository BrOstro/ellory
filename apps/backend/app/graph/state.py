from typing import TypedDict, List, Optional
from datetime import datetime

class ProjectState(TypedDict):
    idea: str
    refined_idea: Optional[str]
    target_audience: Optional[str]
    key_risks: Optional[List[str]]
    suggested_improvements: Optional[List[str]]
    scope_recommendation: Optional[str]
    decisions: List[dict]
    architecture_proposals: List[dict]
    critic_feedbacks: List[dict]
    architecture_approved: bool        # ← new
    status: str
    timestamp: datetime
    revision_count: int