from sqlalchemy.future import select

from .models import Project, Decision, ArchitectureProposal, CriticReview, FullStackStrategy, CodeGeneration, ImplementationPlan, CodeReview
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

    # Save implementation plan
    impl_plan = state.get("implementation_plan")
    if impl_plan:
        phases = impl_plan.get("phases", [])
        phases_summary = [{"name": p["name"], "goal": p["goal"], "file_count": len(p.get("files", []))} for p in phases]
        db.add(ImplementationPlan(
            project_id=project.id,
            phases=phases_summary,
            total_files_estimate=impl_plan.get("total_files_estimate"),
            setup_instructions=impl_plan.get("setup_instructions"),
            next_steps=impl_plan.get("next_steps"),
        ))

    # Save code generation metadata
    code_gen = state.get("code_generation")
    if code_gen:
        key_files = code_gen.get("key_files", [])
        db.add(CodeGeneration(
            project_id=project.id,
            project_structure=code_gen.get("project_structure"),
            setup_instructions=code_gen.get("setup_instructions"),
            next_steps=code_gen.get("next_steps"),
            file_count=len(key_files),
        ))

    # Save final code review
    code_review = state.get("code_review")
    if code_review:
        db.add(CodeReview(
            project_id=project.id,
            approved=code_review.get("approved", False),
            issues=code_review.get("issues", []),
            suggestions=code_review.get("suggestions", []),
            overall_score=code_review.get("overall_score"),
        ))

    await db.commit()
    return project.id