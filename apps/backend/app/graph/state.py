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
    architecture_approved: bool
    status: str
    timestamp: datetime
    revision_count: int
    tech_landscape: Optional[str]
    full_stack_strategy: Optional[dict]
    implementation_plan: Optional[dict]
    code_generation: Optional[dict]
    consistency_issues: Optional[List[str]]
    code_review: Optional[dict]
    code_approved: Optional[bool]
    code_revision_count: Optional[int]
