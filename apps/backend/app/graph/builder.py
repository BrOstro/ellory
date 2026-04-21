import logging

from langgraph.graph import StateGraph, START, END
from .nodes import ceo_refine_idea, make_structured_decision, architect_propose, critic_review, tech_radar_node, \
	full_stack_strategy_node
from .state import ProjectState
from .checkpointer import get_checkpointer

logger = logging.getLogger(__name__)

def should_continue_to_critic(state: ProjectState) -> str:
	"""Conditional routing after Decision Engine"""
	return "architect_propose"


def critic_router(state: ProjectState) -> str:
	approved = state.get("architecture_approved", False)
	revision_count = state.get("revision_count", 0)

	if approved:
		logger.info("Architecture approved by Critic after review")
		return END
	elif revision_count < 3:
		logger.info(f"⚠️ Critic found issues (revision {revision_count}/3) — sending back to Architect")
		return "architect_propose"
	else:
		logger.info("⚠️ Max revisions reached — forcing end with current architecture")
		return END


async def build_ellory_graph():
	"""Build the full Ellory graph with Tech Radar"""
	workflow = StateGraph(ProjectState)

	# Tech Radar runs first to provide fresh tech data
	workflow.add_node("tech_radar", tech_radar_node)
	workflow.add_node("ceo_refine", ceo_refine_idea)
	workflow.add_node("full_stack_strategy", full_stack_strategy_node)
	workflow.add_node("decision_engine", make_structured_decision)
	workflow.add_node("architect_propose", architect_propose)
	workflow.add_node("critic_review", critic_review)

	# Edges
	workflow.add_edge(START, "tech_radar")
	workflow.add_edge("tech_radar", "ceo_refine")
	workflow.add_edge("ceo_refine", "full_stack_strategy")
	workflow.add_edge("full_stack_strategy", "decision_engine")
	workflow.add_edge("decision_engine", "architect_propose")
	workflow.add_edge("architect_propose", "critic_review")

	# Conditional routing for critic loop (max 3 revisions)
	workflow.add_conditional_edges(
		"critic_review",
		critic_router,
		{"architect_propose": "architect_propose", END: END}
	)

	checkpointer = await get_checkpointer()
	return workflow.compile(checkpointer=checkpointer)