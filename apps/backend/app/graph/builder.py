import logging

from langgraph.graph import StateGraph, START, END

from .nodes import (
    ceo_refine_idea, make_structured_decision, architect_propose, critic_review,
    tech_radar_node, full_stack_strategy_node, implementation_planner_node,
    generate_code_node, consistency_fixer_node, code_reviewer_node,
)
from .state import ProjectState
from .checkpointer import get_checkpointer

logger = logging.getLogger(__name__)


def should_continue_decisions(state: ProjectState) -> str:
	if len(state.get("decisions", [])) < 3:
		return "decision_engine"
	return "full_stack_strategy"


def should_generate_code(state: ProjectState) -> str:
	approved = state.get("architecture_approved", False)
	revision_count = state.get("revision_count", 0)
	if approved or revision_count >= 3:
		return "implementation_planner"
	return "architect_propose"


def code_review_router(state: ProjectState) -> str:
	approved = state.get("code_approved", False)
	revision_count = state.get("code_revision_count", 0)
	if approved or revision_count >= 2:
		return END
	return "generate_code"


async def build_ellory_graph():
	workflow = StateGraph(ProjectState)

	workflow.add_node("tech_radar", tech_radar_node)
	workflow.add_node("ceo_refine", ceo_refine_idea)
	workflow.add_node("decision_engine", make_structured_decision)
	workflow.add_node("full_stack_strategy", full_stack_strategy_node)
	workflow.add_node("architect_propose", architect_propose)
	workflow.add_node("critic_review", critic_review)
	workflow.add_node("implementation_planner", implementation_planner_node)
	workflow.add_node("generate_code", generate_code_node)
	workflow.add_node("consistency_fixer", consistency_fixer_node)
	workflow.add_node("code_reviewer", code_reviewer_node)

	workflow.add_edge(START, "tech_radar")
	workflow.add_edge("tech_radar", "ceo_refine")
	workflow.add_edge("ceo_refine", "decision_engine")

	workflow.add_conditional_edges(
		"decision_engine",
		should_continue_decisions,
		{"decision_engine": "decision_engine", "full_stack_strategy": "full_stack_strategy"},
	)

	workflow.add_edge("full_stack_strategy", "architect_propose")
	workflow.add_edge("architect_propose", "critic_review")

	workflow.add_conditional_edges(
		"critic_review",
		should_generate_code,
		{"architect_propose": "architect_propose", "implementation_planner": "implementation_planner"},
	)

	workflow.add_edge("implementation_planner", "generate_code")
	workflow.add_edge("generate_code", "consistency_fixer")
	workflow.add_edge("consistency_fixer", "code_reviewer")

	workflow.add_conditional_edges(
		"code_reviewer",
		code_review_router,
		{"generate_code": "generate_code", END: END},
	)

	checkpointer = await get_checkpointer()
	return workflow.compile(checkpointer=checkpointer)
