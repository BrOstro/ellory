from sqlalchemy import Column, Integer, String, Text, JSON, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    thread_id = Column(String, unique=True, nullable=False, index=True)  # LangGraph thread_id
    idea = Column(Text, nullable=False)
    refined_idea = Column(Text)
    target_audience = Column(Text)
    status = Column(String, default="running")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    decisions = relationship("Decision", back_populates="project", cascade="all, delete-orphan")
    architecture_proposals = relationship("ArchitectureProposal", back_populates="project", cascade="all, delete-orphan")
    critic_reviews = relationship("CriticReview", back_populates="project", cascade="all, delete-orphan")
    full_stack_strategies = relationship("FullStackStrategy", back_populates="project", cascade="all, delete-orphan")
    implementation_plans = relationship("ImplementationPlan", back_populates="project", cascade="all, delete-orphan")
    code_generations = relationship("CodeGeneration", back_populates="project", cascade="all, delete-orphan")
    code_reviews = relationship("CodeReview", back_populates="project", cascade="all, delete-orphan")


class Decision(Base):
    __tablename__ = "decisions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    question = Column(Text, nullable=False)
    participants = Column(JSON)           # list of strings
    options_considered = Column(JSON)
    tradeoffs = Column(JSON)
    final_decision = Column(Text)
    reasoning = Column(Text)
    follow_ups = Column(JSON)
    timestamp = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="decisions")


class ArchitectureProposal(Base):
    __tablename__ = "architecture_proposals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    overview = Column(Text)
    tech_stack = Column(JSON)
    components = Column(JSON)
    data_model_summary = Column(Text)
    scalability_notes = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="architecture_proposals")


class CriticReview(Base):
    __tablename__ = "critic_reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    approved = Column(Boolean, default=False)
    issues = Column(JSON)
    suggestions = Column(JSON)
    overall_score = Column(Integer)
    timestamp = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="critic_reviews")


class FullStackStrategy(Base):
    __tablename__ = "full_stack_strategies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    frontend = Column(Text)
    backend = Column(Text)
    database = Column(Text)
    reasoning = Column(Text)
    key_advantages = Column(JSON)
    potential_drawbacks = Column(JSON)
    recommended_for_this_project = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="full_stack_strategies")


class CodeGeneration(Base):
    __tablename__ = "code_generations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    project_structure = Column(JSON)        # list of file/folder paths
    setup_instructions = Column(Text)
    next_steps = Column(JSON)
    file_count = Column(Integer)
    timestamp = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="code_generations")


class ImplementationPlan(Base):
    __tablename__ = "implementation_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    phases = Column(JSON)               # list of {name, goal, files}
    total_files_estimate = Column(Integer)
    setup_instructions = Column(Text)
    next_steps = Column(JSON)
    timestamp = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="implementation_plans")


class CodeReview(Base):
    __tablename__ = "code_reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    approved = Column(Boolean, default=False)
    issues = Column(JSON)
    suggestions = Column(JSON)
    overall_score = Column(Integer)
    timestamp = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="code_reviews")