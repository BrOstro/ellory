import asyncio
import json
import logging
import os
import re
import time
from datetime import datetime

from .state import ProjectState
from ..core.llm import structured_completion, CODING_MODEL_NAME
from ..core.schemas import (
    IdeaRefinement, DecisionOutput, ArchitectProposal, CriticReview,
    FullStackStrategy, CodeGenerationOutput, GeneratedFile,
    ImplementationPlan, SingleFileOutput, CodeReview, ConsistencyFixes,
)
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
Your job is to turn the user's idea into a clear, realistic, shippable product brief.

Original Idea: {state['idea']}

Rules:
1. PRESERVE explicit user choices — if the user named specific cities, tech stacks, platforms, or features, keep them exactly. Do not silently drop or narrow them.
2. CLARIFY ambiguity — if the user gave options (e.g. "Vue or React"), pick the better fit and explain why in one sentence.
3. SCOPE what is genuinely vague — if the user described a broad vision without specifics, define a concrete MVP slice. Do not over-scope.
4. FLAG trade-offs honestly — if you think a choice is risky or should be reconsidered, say so in suggestions, but still honour what the user asked for.

Focus on target audience, risks, and feasibility. The output should feel like it was written by someone who read the idea carefully, not a sanitised rewrite that discards half of it."""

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

    prior_decisions = [d.get("final_decision") for d in state.get("decisions", [])]
    prior_context = f"\nDecisions already made:\n" + "\n".join(f"  {i+1}. {d}" for i, d in enumerate(prior_decisions)) if prior_decisions else ""

    context = f"""Original Idea: {state.get('idea', '')}
Refined Idea: {state.get('refined_idea', '')}
Target Audience: {state.get('target_audience', '')}
Key Risks: {', '.join(state.get('key_risks', []))}
Suggested Improvements: {', '.join(state.get('suggested_improvements', []))}{prior_context}"""

    prompt = f"""You are Ellory's Decision Engine — a pragmatic decision-making system for an autonomous AI engineering organization.

Current Project Context:
{context}

Your job: Identify the SINGLE most important strategic or technical decision that has NOT yet been made and should be made RIGHT NOW to reduce risk and move the project forward effectively.

Think like a senior engineering lead + product manager. Prioritize decisions around:
- Architecture & tech stack choices
- MVP scope & prioritization — what to cut, not what to add
- Data model / persistence strategy
- Authentication and security approach
- Development velocity vs long-term maintainability
- User experience risks

Favour simple, proven choices over clever ones. An MVP decision should unblock the team, not create new open questions.

Then make that decision with clear options, honest tradeoffs, and actionable follow-ups.

Be concise but thorough. Do not repeat or re-litigate decisions already made."""

    decision: DecisionOutput = await structured_completion(
        prompt=prompt,
        response_model=DecisionOutput,
    )

    decision_record = {
        "question": decision.question,
        "participants": ["CEO", "Architect", "Backend Engineer"],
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


async def full_stack_strategy_node(state: ProjectState) -> ProjectState:
    """Decides the optimal full-stack architecture informed by decisions and tech landscape"""
    logger.info("Full Stack Strategy: Deciding overall architecture...")

    decisions_summary = "\n".join(
        f"  - {d.get('question', '')}: {d.get('final_decision', '')}"
        for d in state.get("decisions", [])
    )

    context = f"""Refined Idea: {state.get('refined_idea')}
Target Audience: {state.get('target_audience')}
Key Risks: {state.get('key_risks', [])}
Suggested Improvements: {state.get('suggested_improvements', [])}

Strategic Decisions Already Made:
{decisions_summary}

Current Tech Landscape:
{state.get('tech_landscape', 'Not available')}"""

    prompt = f"""You are Ellory's Full Stack Strategy Agent.

Project Context:
{context}

Recommend the best overall full-stack architecture for the MVP. Your recommendation MUST be consistent with the strategic decisions already made above.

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


async def architect_propose(state: ProjectState) -> ProjectState:
    revision = state.get("revision_count", 0)
    logger.info("Architect: Proposing system architecture (revision=%d)", revision)
    tech_context = state.get("tech_landscape", "No tech landscape available.")

    critic_feedbacks = state.get("critic_feedbacks", [])
    previous_proposals = state.get("architecture_proposals", [])

    strategy = state.get("full_stack_strategy", {})
    stack_summary = f"Frontend: {strategy.get('frontend')} | Backend: {strategy.get('backend')} | Database: {strategy.get('database')}"

    context = f"""Refined Idea: {state.get('refined_idea')}
Target Audience: {state.get('target_audience')}
Key Risks: {state.get('key_risks', [])}
Chosen Stack: {stack_summary}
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
        "Propose a clean, buildable MVP architecture."
    )

    prompt = f"""You are Ellory's Architect Agent. Use the most current technology information available.
{tech_context}

Project Context:
{context}{revision_history}

{instruction}

Design for an MVP that a small team can ship. The architecture should be simple enough to build now and structured well enough to scale later — but do NOT design for scale you don't need yet. No redundancy requirements, no multi-region, no distributed systems unless the idea explicitly demands it.

Be specific about versions and modern best practices."""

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

    prompt = f"""You are Ellory's Critic Agent — a pragmatic senior engineer who cares about shipping good MVPs, not theoretical perfection.

Project Context:
Refined Idea: {state.get('refined_idea', '')}
Target Audience: {state.get('target_audience', '')}
Key Risks: {state.get('key_risks', [])}
Previous Decisions: {previous_decisions}

Architecture Proposal:
{proposal}

Review this MVP architecture critically but fairly. You are evaluating whether this is a solid foundation to build and ship from — not whether it is ready for 10 million users.

Approve (score >= 7) if:
- The stack is coherent and appropriate for this specific idea
- The data model covers the core use case without obvious gaps
- There are no fatal design flaws that would require a full rewrite later
- A small team could build and ship it in a reasonable timeframe
- It can be evolved and scaled later without starting over

Reject if:
- The architecture has a fundamental mismatch with the requirements
- Core entities or relationships are missing or wrong
- The chosen stack creates unnecessary friction for this type of app
- There is a simpler, more appropriate approach being ignored

Do NOT penalise for:
- Lack of redundancy, HA, or multi-region setup
- Missing caching layers or CDN strategy
- Absence of offline sync unless the idea specifically requires it
- Vendor lock-in concerns unless there is no reasonable escape path
- Features that are out of scope for an MVP

Raise these as suggestions if relevant, but they must not block approval."""

    review: CriticReview = await structured_completion(
        prompt=prompt,
        response_model=CriticReview,
    )

    final_approved = review.approved and review.overall_score >= 7

    logger.info("Critic finished → Approved: %s | Score: %d/10 | Issues: %d", final_approved, review.overall_score, len(review.issues))

    new_state = {**state}
    new_state["critic_feedbacks"] = state.get("critic_feedbacks", []) + [{**review.model_dump(), "timestamp": datetime.utcnow()}]
    new_state["architecture_approved"] = final_approved
    new_state["status"] = "critic_reviewed"
    return new_state


async def implementation_planner_node(state: ProjectState) -> ProjectState:
    """Breaks the approved architecture into ordered implementation phases"""
    logger.info("Implementation Planner: Creating phased build plan...")

    strategy = state.get("full_stack_strategy", {})
    proposals = state.get("architecture_proposals", [])
    architecture = proposals[-1] if proposals else {}
    critic_feedbacks = state.get("critic_feedbacks", [])
    last_feedback = critic_feedbacks[-1] if critic_feedbacks else {}

    context = f"""Project: {state.get('refined_idea')}
Target Audience: {state.get('target_audience')}
Stack: {strategy.get('frontend')} / {strategy.get('backend')} / {strategy.get('database')}

Architecture Overview: {architecture.get('overview', '')}
Components: {architecture.get('components', [])}
Data Model: {architecture.get('data_model_summary', '')}

Critic's Final Suggestions (incorporate into plan):
{chr(10).join(f"  - {s}" for s in last_feedback.get('suggestions', []))}"""

    prompt = f"""You are Ellory's Implementation Planner.

{context}

Break this project into 4-6 ordered implementation phases. Each phase builds on the previous.

CRITICAL RULES:
- Phase 1 MUST be "Dependency Manifest" — generate ONLY the package manifest and config files:
  pubspec.yaml / package.json / requirements.txt / go.mod / Cargo.toml + tsconfig / .env.example / docker-compose.yml etc.
  ALL external packages must be declared here. Later phases may NOT introduce new external dependencies.
- Phase 2 MUST be "Data Models & Types" — all classes, interfaces, enums, and type definitions.
  Every type name defined here is the canonical name for the entire project. No renaming later.
- Subsequent phases: core services/logic → API/backend → UI/frontend → integration & polish
- Each file path must be precise and consistent across phases — if phase 2 defines a type at a given path, every later phase that imports it must use that exact path. No renames, no duplicates.

Include precise file paths."""

    plan: ImplementationPlan = await structured_completion(
        prompt=prompt,
        response_model=ImplementationPlan,
        model=CODING_MODEL_NAME,
    )

    new_state = {**state}
    new_state["implementation_plan"] = plan.model_dump()
    new_state["status"] = "implementation_planned"

    logger.info("Implementation plan: %d phases, ~%d files", len(plan.phases), plan.total_files_estimate)
    return new_state


_BINARY_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".ico", ".bmp", ".webp",
    ".woff", ".woff2", ".ttf", ".eot", ".otf",
    ".mp3", ".mp4", ".wav", ".ogg", ".mov",
    ".pdf", ".zip", ".tar", ".gz",
}


def _is_binary_asset(path: str) -> bool:
    import os
    return os.path.splitext(path)[1].lower() in _BINARY_EXTENSIONS


def _build_base_context(state: ProjectState) -> tuple[str, str]:
    """Returns (base_context, revision_note) strings shared across all generator nodes."""
    strategy = state.get("full_stack_strategy", {})
    proposals = state.get("architecture_proposals", [])
    architecture = proposals[-1] if proposals else {}
    critic_feedbacks = state.get("critic_feedbacks", [])
    last_critic = critic_feedbacks[-1] if critic_feedbacks else {}
    code_revision = state.get("code_revision_count", 0)
    prior_review = state.get("code_review", {})

    base_context = f"""Project: {state.get('refined_idea')}
Target Audience: {state.get('target_audience')}
Stack: {strategy.get('frontend')} / {strategy.get('backend')} / {strategy.get('database')}
Architecture: {architecture.get('overview', '')}
Data Model: {architecture.get('data_model_summary', '')}
Tech Landscape: {state.get('tech_landscape', '')}
Critic Architecture Notes: {last_critic.get('suggestions', [])}"""

    revision_note = ""
    if code_revision > 0 and prior_review:
        revision_note = f"""

Code Review Feedback — you MUST address all of these:
Issues: {prior_review.get('issues', [])}
Suggestions: {prior_review.get('suggestions', [])}"""

    return base_context, revision_note


async def _generate_phase_files(
    phase: dict,
    all_prior_files: list[GeneratedFile],
    symbol_registry: dict[str, list[str]],
    base_context: str,
    revision_note: str,
) -> tuple[list[GeneratedFile], dict[str, list[str]]]:
    """Generate all files for one phase sequentially.

    Returns the generated files and an updated copy of the symbol registry.
    The caller's registry is not mutated.
    """
    phase_files_list = phase["files"]
    total_in_phase = len(phase_files_list)
    generated: list[GeneratedFile] = []
    registry: dict[str, list[str]] = {k: list(v) for k, v in symbol_registry.items()}

    phase_name = phase["name"]

    for i, file_path in enumerate(phase_files_list, 1):
        if _is_binary_asset(file_path):
            logger.info("  [%s %d/%d] Skipping binary asset: %s", phase_name, i, total_in_phase, file_path)
            generated.append(GeneratedFile(
                path=file_path,
                content=f"# Binary asset — add {os.path.basename(file_path)} manually",
                description=f"Binary asset placeholder for {file_path}",
            ))
            continue

        all_files_so_far = all_prior_files + generated
        already_generated = {f.path for f in all_files_so_far}

        prior_summary = (
            "\n\nFiles already created:\n" +
            "\n".join(f"  - {f.path}: {f.description}" for f in all_files_so_far)
            if all_files_so_far else ""
        )
        pending_in_phase = [p for p in phase_files_list if p != file_path and p not in already_generated]
        pending_note = (
            "\n\nOther files being created in this same phase (import from these as needed):\n" +
            "\n".join(f"  - {p}" for p in pending_in_phase)
            if pending_in_phase else ""
        )

        registry_parts = []
        if registry["dependencies"]:
            registry_parts.append("Declared deps (use ONLY these): " + ", ".join(registry["dependencies"]))
        if registry["types"]:
            registry_parts.append("Defined types (use EXACT names): " + ", ".join(registry["types"]))
        if registry["providers"]:
            registry_parts.append("Defined providers/services (use EXACT names): " + ", ".join(registry["providers"]))
        registry_note = (
            "\n\nSymbol registry — do NOT rename:\n" + "\n".join(f"  {p}" for p in registry_parts)
            if registry_parts else ""
        )

        prompt = f"""You are Ellory's Code Generator Agent.

{base_context}{revision_note}

Phase: {phase['name']} — {phase['goal']}
Now generating ONLY this file: {file_path}{prior_summary}{pending_note}{registry_note}

Rules:
- Write complete, production-quality code for this single file
- Follow the chosen stack — do NOT substitute frameworks
- Use TypeScript where applicable; include proper types
- No placeholder TODOs — write real implementations
- Import types/providers using EXACT names from the symbol registry
- Import files using EXACT paths from the files-already-created list"""

        logger.info("  [%s %d/%d] Generating %s", phase_name, i, total_in_phase, file_path)
        file_t0 = time.perf_counter()

        try:
            output: SingleFileOutput = await structured_completion(
                prompt=prompt,
                response_model=SingleFileOutput,
                model=CODING_MODEL_NAME,
            )
        except ValueError:
            logger.error(
                "  [%s %d/%d] All retries failed for %s — inserting placeholder",
                phase_name, i, total_in_phase, file_path,
            )
            output = SingleFileOutput(
                content=f"// TODO: Code generation failed — implement {file_path} manually",
                description=f"Generation failed — placeholder for {file_path}",
            )

        file_elapsed = time.perf_counter() - file_t0
        logger.info(
            "  [%s %d/%d] Done %s — %d chars in %.1fs",
            phase_name, i, total_in_phase, file_path, len(output.content), file_elapsed,
        )

        generated.append(GeneratedFile(path=file_path, content=output.content, description=output.description))

        symbols = _extract_symbols_from_code(output.content)
        registry["types"].extend(symbols["types"])
        registry["providers"].extend(symbols["providers"])
        if _is_manifest(file_path):
            registry["dependencies"].extend(
                _extract_dependencies_from_manifest(file_path, output.content)
            )
        for key in registry:
            registry[key] = list(dict.fromkeys(registry[key]))

    return generated, registry


async def generate_code_node(state: ProjectState) -> dict:
    """Generates all project files.

    Phases 1+2 run sequentially (they define deps/types that later phases import).
    Phases 3+ run concurrently via asyncio.gather — true parallelism, no LangGraph
    barrier gymnastics required.
    """
    from langgraph.config import get_stream_writer
    emit = get_stream_writer()

    plan = state.get("implementation_plan", {})
    phases = plan.get("phases", [])
    base_context, revision_note = _build_base_context(state)

    all_files: list[GeneratedFile] = []
    symbol_registry: dict[str, list[str]] = {"types": [], "providers": [], "dependencies": []}
    total_phases = len(phases)

    # ── Sequential phases (foundational) ──────────────────
    for phase_num, phase in enumerate(phases[:2], 1):
        phase_t0 = time.perf_counter()
        logger.info("generate_code [%d/%d]: sequential '%s' — %d files",
                    phase_num, total_phases, phase["name"], len(phase["files"]))

        new_files, symbol_registry = await _generate_phase_files(
            phase=phase,
            all_prior_files=all_files,
            symbol_registry=symbol_registry,
            base_context=base_context,
            revision_note=revision_note,
        )
        all_files.extend(new_files)

        logger.info("generate_code [%d/%d]: '%s' done in %.1fs — %d files",
                    phase_num, total_phases, phase["name"],
                    time.perf_counter() - phase_t0, len(new_files))
        emit({"type": "phase_complete", "node": "generate_code",
              "phase_name": phase["name"], "file_count": len(new_files),
              "files": [f.path for f in new_files]})

    # ── Parallel phases ────────────────────────────────────
    parallel_phases = phases[2:]
    if parallel_phases:
        seq_snapshot = list(all_files)
        registry_snapshot = {k: list(v) for k, v in symbol_registry.items()}

        logger.info("generate_code: fanning out %d parallel phase(s) — %s",
                    len(parallel_phases), ", ".join(p["name"] for p in parallel_phases))

        async def _run_parallel_phase(phase: dict) -> tuple[str, list[GeneratedFile]]:
            t0 = time.perf_counter()
            logger.info("generate_code: parallel phase '%s' starting — %d files",
                        phase["name"], len(phase["files"]))
            generated, _ = await _generate_phase_files(
                phase=phase,
                all_prior_files=seq_snapshot,
                symbol_registry={k: list(v) for k, v in registry_snapshot.items()},
                base_context=base_context,
                revision_note=revision_note,
            )
            logger.info("generate_code: parallel phase '%s' done in %.1fs — %d files",
                        phase["name"], time.perf_counter() - t0, len(generated))
            emit({"type": "phase_complete", "node": "generate_code",
                  "phase_name": phase["name"], "file_count": len(generated),
                  "files": [f.path for f in generated]})
            return phase["name"], generated

        results = await asyncio.gather(*[_run_parallel_phase(p) for p in parallel_phases])

        # Merge in plan order so imports resolve correctly
        phase_map = {name: files for name, files in results}
        for phase in parallel_phases:
            all_files.extend(phase_map[phase["name"]])

    output = CodeGenerationOutput(
        project_structure=[f.path for f in all_files],
        key_files=all_files,
        setup_instructions=plan.get("setup_instructions", "See README for setup instructions."),
        next_steps=plan.get("next_steps", []),
    )

    code_revision = state.get("code_revision_count", 0)
    logger.info("generate_code: complete — %d total files (revision %d)",
                len(all_files), code_revision + 1)

    return {
        "code_generation": output.model_dump(),
        "code_revision_count": code_revision + 1,
        "status": "code_generated",
    }


_MANIFEST_FILENAMES = {
    "pubspec.yaml", "package.json", "requirements.txt", "go.mod",
    "Cargo.toml", "pom.xml", "build.gradle", "build.gradle.kts",
    "pyproject.toml", "Gemfile", "composer.json", "Package.swift",
}

# Extensions that indicate a manifest even when the filename isn't static (e.g. MyApp.csproj)
_MANIFEST_EXTENSIONS = {".csproj", ".vbproj", ".fsproj"}

_IMPORT_KEYWORDS = ("import ", "from ", "require(", "require ", "use ", "#include", "using ")


def _is_manifest(path: str) -> bool:
    import os
    return (
        os.path.basename(path) in _MANIFEST_FILENAMES
        or os.path.splitext(path)[1] in _MANIFEST_EXTENSIONS
    )


def _extract_symbols_from_code(content: str) -> dict[str, list[str]]:
    """Parse generated code to extract defined type and provider names."""
    types, providers = [], []
    for match in re.finditer(r'\b(?:class|interface|type|struct|enum)\s+(\w+)', content):
        name = match.group(1)
        if name[0].isupper():
            types.append(name)
    for match in re.finditer(r'\b(\w+(?:Provider|Service|Repository|Store|Bloc|Cubit|Notifier))\b', content):
        providers.append(match.group(1))
    return {
        "types": list(dict.fromkeys(types)),
        "providers": list(dict.fromkeys(providers)),
    }


def _extract_dependencies_from_manifest(path: str, content: str) -> list[str]:
    """Parse a manifest file to extract declared dependency names."""
    deps: list[str] = []
    basename = os.path.basename(path)

    if basename == "package.json":
        try:
            data = json.loads(content)
            for section in ("dependencies", "devDependencies", "peerDependencies"):
                deps.extend(data.get(section, {}).keys())
        except Exception:
            pass
    elif basename == "pubspec.yaml":
        in_deps = False
        for line in content.splitlines():
            stripped = line.strip()
            if stripped.startswith(("dependencies:", "dev_dependencies:")):
                in_deps = True
                continue
            if in_deps:
                if line.startswith("  ") and ":" in line and not stripped.startswith("#"):
                    dep = stripped.split(":")[0].strip()
                    if dep:
                        deps.append(dep)
                elif line and not line.startswith(" "):
                    in_deps = False
    elif basename in ("requirements.txt", "Gemfile"):
        for line in content.splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                deps.append(re.split(r'[>=<!\[ ]', line)[0].strip())

    return list(dict.fromkeys(d for d in deps if d))


def _extract_imports(content: str) -> list[str]:
    lines = content.splitlines()
    result = []
    in_go_import_block = False
    for line in lines:
        stripped = line.strip()
        # Go block imports: `import (` ... `)`
        if stripped == "import (":
            in_go_import_block = True
            result.append(stripped)
            continue
        if in_go_import_block:
            if stripped == ")":
                in_go_import_block = False
            elif stripped:
                result.append(f"import {stripped}")
            continue
        if stripped.startswith(_IMPORT_KEYWORDS):
            result.append(stripped)
    return result[:15]


async def consistency_fixer_node(state: ProjectState) -> ProjectState:
    """Cross-references imports against the file listing and generates fixes for broken references"""
    code_gen = state.get("code_generation", {})
    file_count = len(code_gen.get("key_files", []))
    logger.info("Consistency Fixer: Checking cross-references across %d files...", file_count)
    t0 = time.perf_counter()

    code_gen = state.get("code_generation", {})
    key_files = code_gen.get("key_files", [])
    strategy = state.get("full_stack_strategy", {})

    file_index = {f["path"]: f for f in key_files}
    all_paths = sorted(file_index.keys())

    # Full content for manifest files (they're small and critical)
    manifest_sections = []
    for f in key_files:
        if _is_manifest(f["path"]):
            manifest_sections.append(f"=== {f['path']} ===\n{f['content']}")

    # Import lines from every file — compact but complete
    import_lines = []
    for f in key_files:
        lines = _extract_imports(f["content"])
        if lines:
            import_lines.append(f"  {f['path']}:\n" + "\n".join(f"    {l}" for l in lines))

    prompt = f"""You are Ellory's Consistency Fixer — a compiler-minded engineer doing a final cross-reference pass.

Project: {state.get('refined_idea')}
Stack: {strategy.get('frontend')} / {strategy.get('backend')} / {strategy.get('database')}

All generated file paths ({len(all_paths)} total):
{chr(10).join(f"  {p}" for p in all_paths)}

Manifest files (full content):
{chr(10).join(manifest_sections) if manifest_sections else "  (none found)"}

Import statements from all files:
{chr(10).join(import_lines[:40])}

Your job — find ALL of the following and generate fixes:
1. Imports referencing a file path that doesn't exist in the file listing above → generate the missing file
2. Type/class names used in imports that don't match any defined type → patch the importing file with the correct name
3. External packages used in code but absent from the manifest → patch the manifest to add them
4. Providers/services/constants referenced but never defined → generate the missing definition file
5. Build-tool generated files referenced (e.g. *.g.dart, *.freezed.dart, *.generated.cs, *.pb.go, prisma generated client, etc.) → note in issues; flag clearly that these must be produced by the build tool, not manually written

For each fix: either add a new file or replace an existing file entirely with a corrected version.
Only generate fixes for real compilation blockers. Do not invent improvements."""

    fixes: ConsistencyFixes = await structured_completion(
        prompt=prompt,
        response_model=ConsistencyFixes,
        model=CODING_MODEL_NAME,
    )

    # Merge fixes back: replacements overwrite, new files are added
    for f in fixes.patched_files + fixes.new_files:
        file_index[f.path] = f.model_dump()

    updated_files = list(file_index.values())
    new_code_gen = {
        **code_gen,
        "key_files": updated_files,
        "project_structure": [f["path"] for f in updated_files],
    }

    elapsed = time.perf_counter() - t0
    logger.info(
        "Consistency fixer done in %.1fs — %d issues | %d new files | %d patches",
        elapsed, len(fixes.issues_found), len(fixes.new_files), len(fixes.patched_files),
    )
    for issue in fixes.issues_found:
        logger.info("  issue: %s", issue)

    new_state = {**state}
    new_state["code_generation"] = new_code_gen
    new_state["consistency_issues"] = fixes.issues_found
    new_state["status"] = "consistency_fixed"
    return new_state


async def code_reviewer_node(state: ProjectState) -> ProjectState:
    """Reviews the generated code for quality, consistency, and completeness"""
    t0 = time.perf_counter()
    logger.info("Code Reviewer: Reviewing generated codebase...")

    code_gen = state.get("code_generation", {})
    key_files = code_gen.get("key_files", [])
    strategy = state.get("full_stack_strategy", {})
    consistency_issues = state.get("consistency_issues", [])

    # Full content for manifest files; import summary for everything else
    manifest_content = []
    import_summary = []
    for f in key_files:
        if _is_manifest(f["path"]):
            manifest_content.append(f"=== {f['path']} ===\n{f['content']}")
        else:
            lines = _extract_imports(f["content"])
            if lines:
                import_summary.append(f"  {f['path']}:\n" + "\n".join(f"    {l}" for l in lines))

    prompt = f"""You are Ellory's Code Reviewer — a senior engineer doing a thorough quality pass on a generated MVP codebase.

Project: {state.get('refined_idea')}
Stack: {strategy.get('frontend')} / {strategy.get('backend')} / {strategy.get('database')}
Total files: {len(key_files)}

Manifest files (full content):
{chr(10).join(manifest_content) if manifest_content else "  (none found — this is a blocker)"}

Import summary (all import lines from all files):
{chr(10).join(import_summary[:35])}

Known remaining issues from consistency pass:
{chr(10).join(f"  - {i}" for i in consistency_issues) if consistency_issues else "  (none)"}

Review across two dimensions:

COMPILATION & STARTUP — these are hard blockers:
- Missing critical entry points or stack-specific boilerplate (AppDelegate, main.dart, index.ts, etc.)
- Broken imports or missing files that would prevent the build
- Would this compile and start?

CODE QUALITY — these are also blockers at score >= 8:
- Hardcoded secrets, API keys, passwords, or tokens anywhere in source files (must use env vars / config)
- Business logic mixed directly into route handlers or UI components (controllers/services should be separate)
- No separation between data access and business logic (repositories/services pattern should be present)
- God classes or functions doing too many unrelated things
- Missing error handling at I/O boundaries (API calls, DB queries, file reads)
- Untestable code: business logic that cannot be unit tested without spinning up a server or database
- Direct instantiation of dependencies inside functions instead of injection or factory patterns

Do NOT penalise for:
- Incomplete features or missing UI polish
- Lack of tests (the structure should be testable, but the tests themselves are not generated)
- Missing optimisations or caching

Set approved=true only if score >= 8. A codebase that would compile but has hardcoded secrets or zero separation of concerns should score no higher than 6."""

    review: CodeReview = await structured_completion(
        prompt=prompt,
        response_model=CodeReview,
        model=CODING_MODEL_NAME,
    )

    final_approved = review.approved and review.overall_score >= 8

    elapsed = time.perf_counter() - t0
    logger.info(
        "Code review done in %.1fs — Approved: %s | Score: %d/10 | Issues: %d",
        elapsed, final_approved, review.overall_score, len(review.issues),
    )
    for issue in review.issues:
        logger.info("  issue: %s", issue)

    new_state = {**state}
    new_state["code_review"] = {**review.model_dump(), "timestamp": datetime.utcnow()}
    new_state["code_approved"] = final_approved
    new_state["status"] = "code_reviewed"
    return new_state
