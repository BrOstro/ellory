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

class FullStackStrategy(BaseModel):
    """High-level full-stack architecture decision"""
    frontend: str = Field(..., description="Frontend choice (Next.js, React Native + Expo, etc.)")
    backend: str = Field(..., description="Backend strategy (Next.js API routes, FastAPI, ASP.NET, Supabase/Firebase BaaS, etc.)")
    database: str = Field(..., description="Database choice")
    reasoning: str = Field(..., description="Why this full-stack combination is optimal")
    key_advantages: List[str]
    potential_drawbacks: List[str]
    recommended_for_this_project: str = Field(..., description="Why this fits the idea, audience, and risks")

class GeneratedFile(BaseModel):
    path: str
    content: str
    description: str = Field(..., description="What this file does")


class CodeGenerationOutput(BaseModel):
    project_structure: List[str] = Field(..., description="List of files/folders created")
    key_files: List[GeneratedFile]
    setup_instructions: str = Field(..., description="How to run the generated project")
    next_steps: List[str]


class ImplementationPhase(BaseModel):
    name: str = Field(..., description="Short phase name, e.g. 'Project scaffold'")
    goal: str = Field(..., description="What this phase accomplishes")
    files: List[str] = Field(..., description="Files to create in this phase")


class ImplementationPlan(BaseModel):
    phases: List[ImplementationPhase] = Field(..., description="Ordered implementation phases (3-5)")
    total_files_estimate: int
    setup_instructions: str = Field(..., description="How to install and run the completed project")
    next_steps: List[str] = Field(..., description="Recommended steps after initial generation")


class SingleFileOutput(BaseModel):
    """Output for a single generated file — avoids token-limit truncation from multi-file responses"""
    content: str = Field(..., description="Complete file content")
    description: str = Field(..., description="One-line summary of what this file does")


class ConsistencyFixes(BaseModel):
    issues_found: List[str] = Field(..., description="Each issue identified (broken import, missing dep, name mismatch, etc.)")
    new_files: List[GeneratedFile] = Field(default_factory=list, description="Missing files to add")
    patched_files: List[GeneratedFile] = Field(default_factory=list, description="Existing files to replace with corrected versions")


class CodeReview(BaseModel):
    approved: bool = Field(..., description="True if code quality is acceptable for an MVP")
    issues: List[str] = Field(default_factory=list, description="Problems found in the generated code")
    suggestions: List[str] = Field(default_factory=list, description="Specific improvements to make")
    overall_score: int = Field(..., description="1-10 quality score", ge=1, le=10)