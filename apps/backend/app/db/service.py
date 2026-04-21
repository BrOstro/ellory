from sqlalchemy.future import select

from .models import Project, Decision, ArchitectureProposal, CriticReview, FullStackStrategy
from ..graph.state import ProjectState


async def save_project_run(db, thread_id: str, state: ProjectState) -> int:
    """Save or update the full project run. Returns the project ID."""
    # Get or create project
    result = await db.execute(select(Project).where(Project.thread_id == thread_id))
    project = result.scalar_one_or_none()

    if not project:
        project = Project(
            thread_id=thread_id,
            idea=state.get("idea", ""),
            refined_idea=state.get("refined_idea"),
            target_audience=state.get("target_audience"),
            status=state.get("status", "completed")
        )
        db.add(project)
        await db.flush()  # Get the ID

    # Save decisions
    for dec in state.get("decisions", []):
        decision = Decision(
            project_id=project.id,
            question=dec.get("question"),
            participants=dec.get("participants"),
            options_considered=dec.get("options_considered"),
            tradeoffs=dec.get("tradeoffs"),
            final_decision=dec.get("final_decision"),
            reasoning=dec.get("reasoning"),
            follow_ups=dec.get("follow_ups"),
            timestamp=dec.get("timestamp")
        )
        db.add(decision)

    # Save architecture proposals
    for arch in state.get("architecture_proposals", []):
        proposal = ArchitectureProposal(
            project_id=project.id,
            overview=arch.get("overview"),
            tech_stack=arch.get("tech_stack"),
            components=arch.get("components"),
            data_model_summary=arch.get("data_model_summary"),
            scalability_notes=arch.get("scalability_notes"),
            timestamp=arch.get("timestamp"),
        )
        db.add(proposal)

    # Save critic reviews
    for critic in state.get("critic_feedbacks", []):
        review = CriticReview(
            project_id=project.id,
            approved=critic.get("approved", False),
            issues=critic.get("issues", []),
            suggestions=critic.get("suggestions", []),
            overall_score=critic.get("overall_score"),
            timestamp=critic.get("timestamp"),
        )
        db.add(review)

    # Save full stack strategy
    strategy = state.get("full_stack_strategy")
    if strategy:
        db.add(FullStackStrategy(
            project_id=project.id,
            frontend=strategy.get("frontend"),
            backend=strategy.get("backend"),
            database=strategy.get("database"),
            reasoning=strategy.get("reasoning"),
            key_advantages=strategy.get("key_advantages"),
            potential_drawbacks=strategy.get("potential_drawbacks"),
            recommended_for_this_project=strategy.get("recommended_for_this_project"),
            timestamp=strategy.get("timestamp"),
        ))

    await db.commit()
    return project.id