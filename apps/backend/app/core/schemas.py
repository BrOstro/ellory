from pydantic import BaseModel, Field
from typing import List, Optional


class IdeaRefinement(BaseModel):
    """CEO Agent output for idea refinement"""
    refined_idea: str = Field(..., description="Clear, scoped product brief")
    target_audience: str = Field(..., description="Primary target users")
    key_risks: List[str] = Field(..., description="Potential risks and challenges")
    suggested_improvements: List[str] = Field(..., description="Recommended enhancements or pivots")
    scope_recommendation: Optional[str] = Field(None, description="Any additional scoping advice")


class DecisionOutput(BaseModel):
    """Structured Decision Engine output"""
    question: str
    participants: List[str]
    options_considered: List[str]
    tradeoffs: List[str]
    final_decision: str
    reasoning: str
    follow_ups: List[str]

class ArchitectProposal(BaseModel):
    """Architect Agent output"""
    overview: str = Field(..., description="High-level architecture overview")
    tech_stack: dict = Field(..., description="Key technologies and why")
    components: List[str] = Field(..., description="Main components (frontend, backend, db, etc.)")
    data_model_summary: str = Field(..., description="High-level data model")
    scalability_notes: str = Field(..., description="Scaling and performance considerations")

class CriticReview(BaseModel):
    """Critic Agent output"""
    approved: bool = Field(..., description="True if architecture is solid")
    issues: List[str] = Field(default_factory=list, description="Flaws, risks, or improvements needed")
    suggestions: List[str] = Field(default_factory=list, description="Specific recommendations")
    overall_score: int = Field(..., description="1-10 score", ge=1, le=10)