import logging
from datetime import datetime

from .state import ProjectState
from ..core.llm import structured_completion
from ..core.schemas import IdeaRefinement, DecisionOutput, ArchitectProposal, CriticReview, FullStackStrategy
from ..tools.tech_radar import tech_radar

logger = logging.getLogger(__name__)

async def tech_radar_node(state: ProjectState) -> ProjectState:
    """Runs at the start of every project to provide up-to-date tech information"""
    logger.info("Tech Radar: Fetching latest technology landscape...")

    try:
        landscape = await tech_radar.get_latest_landscape()
        logger.info("Tech Radar baseline loaded")
    except Exception as e:
        logger.warning(f"Tech Radar failed: {e}")
        landscape = "Current Tech Landscape: Unable to fetch latest versions at this time. Use best knowledge available."

    new_state = {**state}
    new_state["tech_landscape"] = landscape
    new_state["status"] = "tech_radar_complete"

    return new_state

async def ceo_refine_idea(state: ProjectState) -> ProjectState:
    """CEO Agent: Refines the raw user idea with structured output"""
    logger.info("CEO: Refining idea — '%s'", state['idea'][:80])

    prompt = f"""You are the CEO of Ellory, an autonomous AI engineering organization.
Your job is to challenge and refine the initial idea into a clear, realistic, production-worthy product brief.

Original Idea: {state['idea']}

Be critical. Focus on target audience, risks, scope, and feasibility.
Suggest improvements or pivots if the original idea is too broad or risky."""

    refined: IdeaRefinement = await structured_completion(
        prompt=prompt,
        response_model=IdeaRefinement,
    )

    logger.info("CEO: Idea refined — audience=%r risks=%d", refined.target_audience, len(refined.key_risks))

    return {
        **state,
        "refined_idea": refined.refined_idea,
        "target_audience": refined.target_audience,
        "key_risks": refined.key_risks,
        "suggested_improvements": refined.suggested_improvements,
        "scope_recommendation": getattr(refined, "scope_recommendation", None),
        "status": "idea_refined",
    }


async def make_structured_decision(state: ProjectState) -> ProjectState:
    """Dynamic Decision Engine — identifies and makes the most important next decision"""
    decision_num = len(state.get("decisions", [])) + 1
    logger.info("Decision Engine: Making decision #%d", decision_num)

    context = f"""Original Idea: {state.get('idea', '')}
Refined Idea: {state.get('refined_idea', '')}
Target Audience: {state.get('target_audience', '')}
Key Risks: {', '.join(state.get('key_risks', []))}
Suggested Improvements: {', '.join(state.get('suggested_improvements', []))}"""

    prompt = f"""You are Ellory's Decision Engine — a rigorous, production-minded decision-making system for an autonomous AI engineering organization.

Current Project Context:
{context}

Your job: Identify the SINGLE most important strategic or technical decision that should be made RIGHT NOW to reduce risk and move the project forward effectively.

Think like a senior engineering lead + product manager. Prioritize decisions around:
- Architecture & tech stack choices
- MVP scope & prioritization
- Data model / persistence strategy
- Authentication, security, and privacy (especially important for family data)
- Development velocity vs long-term maintainability
- User experience risks (especially retention for busy parents)

Then make that decision with clear options, honest tradeoffs, and actionable follow-ups.

Be concise but thorough."""

    decision: DecisionOutput = await structured_completion(
        prompt=prompt,
        response_model=DecisionOutput,
    )

    decision_record = {
        "question": decision.question,
        "participants": ["CEO", "Architect", "Backend Engineer"],  # Fixed to internal team
        "options_considered": decision.options_considered,
        "tradeoffs": decision.tradeoffs,
        "final_decision": decision.final_decision,
        "reasoning": decision.reasoning,
        "follow_ups": decision.follow_ups,
        "timestamp": datetime.utcnow(),
    }

    logger.info("Decision Engine: Decided — Q=%r → %r", decision.question[:60], decision.final_decision[:60])

    new_state = {**state}
    new_state["decisions"] = state.get("decisions", []) + [decision_record]
    new_state["status"] = "decision_made"

    return new_state

async def architect_propose(state: ProjectState) -> ProjectState:
    revision = state.get("revision_count", 0)
    logger.info("Architect: Proposing system architecture (revision=%d)", revision)
    tech_context = state.get("tech_landscape", "No tech landscape available.")

    critic_feedbacks = state.get("critic_feedbacks", [])
    previous_proposals = state.get("architecture_proposals", [])

    context = f"""Refined Idea: {state.get('refined_idea')}
Target Audience: {state.get('target_audience')}
Key Risks: {state.get('key_risks', [])}
Previous Decisions: {[d.get('final_decision') for d in state.get('decisions', [])]}"""

    revision_history = ""
    if critic_feedbacks:
        history_parts = []
        for i, (proposal, feedback) in enumerate(zip(previous_proposals, critic_feedbacks), 1):
            history_parts.append(f"""--- Revision {i} ---
Your proposal overview: {proposal.get('overview', 'N/A')}
Tech stack: {proposal.get('tech_stack', {})}

Critic score: {feedback.get('overall_score')}/10
Critic issues:
{chr(10).join(f"  - {issue}" for issue in feedback.get('issues', []))}
Critic suggestions:
{chr(10).join(f"  - {s}" for s in feedback.get('suggestions', []))}""")
        revision_history = "\n\nPREVIOUS REVISION HISTORY (you MUST address all issues listed below):\n" + "\n\n".join(history_parts)

    is_revision = revision > 0
    instruction = (
        f"You are revising your architecture for the {revision + 1}{'st' if revision == 0 else 'nd' if revision == 1 else 'rd' if revision == 2 else 'th'} time. "
        "You MUST directly and explicitly address every issue and suggestion from the critic's previous reviews. "
        "Do not repeat the same approach — make concrete, meaningful changes."
        if is_revision else
        "Propose a clean, production-grade architecture for the MVP."
    )

    prompt = f"""You are Ellory's Architect Agent. Use the most current technology information available.
{tech_context}

Project Context:
{context}{revision_history}

{instruction} Be specific about versions and modern best practices."""

    proposal: ArchitectProposal = await structured_completion(
        prompt=prompt,
        response_model=ArchitectProposal,
    )

    logger.info("Architect: Proposal complete — components=%d overview=%r", len(proposal.components), proposal.overview[:80])

    new_state = {**state}
    new_state["architecture_proposals"] = state.get("architecture_proposals", []) + [{**proposal.model_dump(), "timestamp": datetime.utcnow()}]
    new_state["revision_count"] = state.get("revision_count", 0) + 1
    new_state["status"] = "architecture_proposed"
    return new_state


async def critic_review(state: ProjectState) -> ProjectState:
    logger.info("Critic: Reviewing architecture proposal")

    proposals = state.get("architecture_proposals", [])
    proposal = proposals[-1] if proposals else {}
    previous_decisions = [d.get("final_decision") for d in state.get("decisions", [])]

    prompt = f"""You are Ellory's Critic Agent — a senior staff engineer who is extremely skeptical and focused on shipping high-quality production systems with minimal risk.

    Project Context:
    Refined Idea: {state.get('refined_idea', '')}
    Target Audience: {state.get('target_audience', '')}
    Key Risks: {state.get('key_risks', [])}
    Previous Decisions: {previous_decisions}

    Architecture Proposal:
    {proposal}

    Your job is to **brutally** review this proposal.

    Only set `approved = true` if the proposal is excellent (score **9 or higher**) and adequately addresses the major risks, especially:
    - Privacy & security for financial/expense data
    - Offline support and sync conflict resolution
    - Calculation accuracy and dispute prevention
    - Simplicity for fast iteration
    - Avoidance of dangerous vendor lock-in without escape hatches

    If there are meaningful issues, be honest. Do not approve mediocre work."""

    review: CriticReview = await structured_completion(
        prompt=prompt,
        response_model=CriticReview,
    )

    final_approved = review.approved and review.overall_score >= 9

    logger.info(f"Critic finished → Approved: {final_approved} | Score: {review.overall_score}/10 | Issues: {len(review.issues)}")

    new_state = {**state}
    new_state["critic_feedbacks"] = state.get("critic_feedbacks", []) + [{**review.model_dump(), "timestamp": datetime.utcnow()}]
    new_state["architecture_approved"] = final_approved
    new_state["status"] = "critic_reviewed"
    return new_state

async def full_stack_strategy_node(state: ProjectState) -> ProjectState:
    """Decides the optimal full-stack architecture (frontend + backend + DB)"""
    logger.info("🏗️ Full Stack Strategy: Deciding overall architecture...")

    context = f"""Refined Idea: {state.get('refined_idea')}
Target Audience: {state.get('target_audience')}
Key Risks: {state.get('key_risks', [])}
Suggested Improvements: {state.get('suggested_improvements', [])}"""

    prompt = f"""You are Ellory's Full Stack Strategy Agent.

Project Context:
{context}

Recommend the best overall full-stack architecture for the MVP.
You are free to choose any reasonable combination:
- Frontend: Next.js, React Native + Expo, Vue/Nuxt, etc.
- Backend: Next.js API routes, dedicated FastAPI/Python, ASP.NET, Supabase/Firebase BaaS, Node.js/Express, etc.
- Database: PostgreSQL, Supabase Postgres, MongoDB, etc.

Be pragmatic. Consider development velocity, scalability, maintenance, team familiarity (assume Python/JS expertise unless specified), offline needs, real-time requirements, and cost."""

    strategy: FullStackStrategy = await structured_completion(
        prompt=prompt,
        response_model=FullStackStrategy,
    )

    new_state = {**state}
    new_state["full_stack_strategy"] = {**strategy.model_dump(), "timestamp": datetime.utcnow()}
    new_state["status"] = "full_stack_strategy_decided"

    logger.info("Full stack chosen → Frontend: %s | Backend: %s", strategy.frontend, strategy.backend)
    return new_state