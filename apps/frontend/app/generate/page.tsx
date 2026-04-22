"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useRef, useState } from "react";

// ── Types ──────────────────────────────────────────────

type StreamStatus = "connecting" | "streaming" | "done" | "error";

interface RefinementEvent {
  type: "refinement";
  node: string;
  refined_idea: string | null;
  target_audience: string | null;
  key_risks: string[];
}

interface DecisionEvent {
  type: "decision";
  node: string;
  data: {
    question: string;
    final_decision: string | null;
    reasoning: string | null;
    options_considered?: string[];
    tradeoffs?: string[];
  };
}

interface FullStackStrategyEvent {
  type: "full_stack_strategy";
  node: string;
  data: {
    frontend?: string;
    backend?: string;
    database?: string;
    reasoning?: string;
  };
}

interface ArchitectureEvent {
  type: "architecture";
  node: string;
  data: {
    overview?: string;
    tech_stack?: Record<string, string> | string[];
  };
  revision: number;
}

interface CriticReviewEvent {
  type: "critic_review";
  node: string;
  data: {
    overall_score?: number;
    issues?: string[];
    suggestions?: string[];
  };
  approved: boolean;
}

interface ImplementationPlanEvent {
  type: "implementation_plan";
  node: string;
  data: {
    total_files_estimate?: number;
    phases?: Array<{ name: string; goal: string; file_count: number }>;
  };
}

interface PhaseCompleteEvent {
  type: "phase_complete";
  node: string;
  phase_name: string;
  file_count: number;
  files: string[];
}

interface CodeGenerationEvent {
  type: "code_generation";
  node: string;
  file_count: number;
  revision: number;
}

interface ConsistencyFixEvent {
  type: "consistency_fix";
  node: string;
  issues_count: number;
  issues: string[];
}

interface CodeReviewEvent {
  type: "code_review";
  node: string;
  data: {
    overall_score?: number;
    issues?: string[];
    suggestions?: string[];
  };
  approved: boolean;
}

type StreamEvent =
  | RefinementEvent
  | DecisionEvent
  | FullStackStrategyEvent
  | ArchitectureEvent
  | CriticReviewEvent
  | ImplementationPlanEvent
  | CodeGenerationEvent
  | ConsistencyFixEvent
  | CodeReviewEvent;

// ── Shared sub-components ──────────────────────────────

function SectionLabel({ children }: { children: React.ReactNode }) {
  return (
    <p className="text-[10px] font-mono uppercase tracking-[0.12em] text-muted-foreground/50 mb-2">
      {children}
    </p>
  );
}

function Tag({ label, className }: { label: string; className: string }) {
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded ${className}`}>
      {label}
    </span>
  );
}

// ── Event card components ──────────────────────────────

function RefinementCard({ event }: { event: RefinementEvent }) {
  return (
    <div className="flex flex-col gap-4">
      {event.refined_idea && (
        <p className="text-sm text-muted-foreground/90 leading-relaxed border-l-2 border-violet-500/40 pl-4">
          {event.refined_idea}
        </p>
      )}
      {event.target_audience && (
        <div>
          <SectionLabel>Target audience</SectionLabel>
          <p className="text-sm text-muted-foreground/85 leading-relaxed">
            {event.target_audience}
          </p>
        </div>
      )}
      {event.key_risks && event.key_risks.length > 0 && (
        <div>
          <SectionLabel>Key risks</SectionLabel>
          <div className="flex flex-wrap gap-1.5">
            {event.key_risks.map((risk, i) => (
              <Tag
                key={i}
                label={risk}
                className="border border-violet-500/20 bg-violet-500/5 text-violet-300 text-[11px] font-mono"
              />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function DecisionCard({ event }: { event: DecisionEvent }) {
  return (
    <div className="flex flex-col gap-4">
      <h3 className="text-sm font-medium leading-relaxed">{event.data.question}</h3>
      {event.data.final_decision && (
        <div className="rounded-md border-l-2 border-l-violet-500/40 bg-violet-500/5 px-4 py-3">
          <SectionLabel>Chosen</SectionLabel>
          <p className="text-sm font-medium leading-relaxed text-violet-200">
            {event.data.final_decision}
          </p>
        </div>
      )}
      {event.data.reasoning && (
        <p className="text-sm text-muted-foreground/90 leading-relaxed">
          {event.data.reasoning}
        </p>
      )}
    </div>
  );
}

function FullStackStrategyCard({ event }: { event: FullStackStrategyEvent }) {
  const stack = [
    { label: "Frontend", value: event.data.frontend },
    { label: "Backend", value: event.data.backend },
    { label: "Database", value: event.data.database },
  ].filter((s) => s.value);

  return (
    <div className="flex flex-col gap-4">
      {stack.length > 0 && (
        <div className="flex flex-col gap-2">
          {stack.map(({ label, value }) => (
            <div
              key={label}
              className="rounded-md border-l-2 border-l-emerald-500/40 bg-emerald-500/5 px-4 py-3"
            >
              <SectionLabel>{label}</SectionLabel>
              <p className="text-sm font-medium leading-relaxed text-emerald-200">{value}</p>
            </div>
          ))}
        </div>
      )}
      {event.data.reasoning && (
        <p className="text-sm text-muted-foreground/90 leading-relaxed">{event.data.reasoning}</p>
      )}
    </div>
  );
}

function ArchitectureCard({ event }: { event: ArchitectureEvent }) {
  const techStack = event.data.tech_stack
    ? Array.isArray(event.data.tech_stack)
      ? event.data.tech_stack
      : Object.keys(event.data.tech_stack)
    : [];

  return (
    <div className="flex flex-col gap-4">
      {event.data.overview && (
        <p className="text-sm text-muted-foreground/90 leading-relaxed">{event.data.overview}</p>
      )}
      {techStack.length > 0 && (
        <div className="flex flex-wrap gap-1.5">
          {techStack.map((tech, i) => (
            <Tag
              key={i}
              label={tech}
              className="border border-sky-500/20 bg-sky-500/5 text-sky-300 text-[11px] font-mono"
            />
          ))}
        </div>
      )}
    </div>
  );
}

function CriticReviewCard({ event }: { event: CriticReviewEvent }) {
  const approved = event.approved;
  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center gap-3">
        <div className="flex items-baseline gap-0.5">
          <span className="text-3xl font-bold font-mono tracking-tighter leading-none">
            {event.data.overall_score ?? "–"}
          </span>
          <span className="text-sm text-muted-foreground/50 font-mono">/10</span>
        </div>
        <span
          className={`text-[11px] font-mono px-2 py-0.5 rounded border ${
            approved
              ? "border-emerald-500/20 bg-emerald-500/10 text-emerald-400"
              : "border-red-500/20 bg-red-500/10 text-red-400"
          }`}
        >
          {approved ? "✓ Approved" : "✕ Rejected"}
        </span>
      </div>
      {event.data.issues && event.data.issues.length > 0 && (
        <div>
          <SectionLabel>Issues</SectionLabel>
          <ul className="flex flex-col gap-2.5">
            {event.data.issues.map((issue, i) => (
              <li key={i} className="flex gap-2.5 text-sm text-muted-foreground/85 leading-relaxed">
                <span className="text-red-400/50 shrink-0 mt-px text-[11px] font-mono">✗</span>
                {issue}
              </li>
            ))}
          </ul>
        </div>
      )}
      {event.data.suggestions && event.data.suggestions.length > 0 && (
        <div className={event.data.issues && event.data.issues.length > 0 ? "border-t border-border/40 pt-4" : ""}>
          <SectionLabel>Suggestions</SectionLabel>
          <ul className="flex flex-col gap-2.5">
            {event.data.suggestions.map((s, i) => (
              <li key={i} className="flex gap-2.5 text-sm text-muted-foreground/85 leading-relaxed">
                <span className="shrink-0 mt-px text-[11px] font-mono text-amber-400/55">→</span>
                {s}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

function ImplementationPlanCard({ event }: { event: ImplementationPlanEvent }) {
  return (
    <div className="flex flex-col gap-4">
      {event.data.total_files_estimate != null && (
        <div className="flex items-center gap-2">
          <span className="text-sm text-muted-foreground/70">
            <span className="text-2xl font-bold font-mono tracking-tighter text-foreground leading-none">
              {event.data.total_files_estimate}
            </span>{" "}
            files estimated
          </span>
        </div>
      )}
      {event.data.phases && event.data.phases.length > 0 && (
        <div className="flex flex-col gap-2">
          <SectionLabel>Phases</SectionLabel>
          {event.data.phases.map((phase, i) => (
            <div
              key={i}
              className="rounded-md border-l-2 border-l-cyan-500/40 bg-cyan-500/5 px-4 py-3"
            >
              <div className="flex items-center justify-between gap-2 mb-1">
                <span className="text-[11px] font-mono font-semibold text-cyan-200">
                  {i + 1}. {phase.name}
                </span>
                <span className="text-[10px] font-mono text-muted-foreground/50 shrink-0">
                  {phase.file_count} {phase.file_count === 1 ? "file" : "files"}
                </span>
              </div>
              <p className="text-xs text-muted-foreground/75 leading-relaxed">{phase.goal}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}


function CodeGenerationCard({ event }: { event: CodeGenerationEvent }) {
  return (
    <div className="flex items-center gap-2">
      <span className="text-sm text-muted-foreground/70">
        <span className="text-2xl font-bold font-mono tracking-tighter text-foreground leading-none">
          {event.file_count}
        </span>{" "}
        files generated
      </span>
    </div>
  );
}

function ConsistencyFixCard({ event }: { event: ConsistencyFixEvent }) {
  return (
    <div className="flex flex-col gap-4">
      <p className="text-sm text-muted-foreground/70">
        <span className="text-foreground font-mono font-semibold">{event.issues_count}</span>{" "}
        {event.issues_count === 1 ? "issue" : "issues"} resolved
      </p>
      {event.issues && event.issues.length > 0 && (
        <ul className="flex flex-col gap-2">
          {event.issues.map((issue, i) => (
            <li key={i} className="flex gap-2.5 text-sm text-muted-foreground/85 leading-relaxed">
              <span className="text-orange-400/50 shrink-0 mt-px text-[11px] font-mono">✗</span>
              {issue}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function CodeReviewCard({ event }: { event: CodeReviewEvent }) {
  const approved = event.approved;
  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center gap-3">
        <div className="flex items-baseline gap-0.5">
          <span className="text-3xl font-bold font-mono tracking-tighter leading-none">
            {event.data.overall_score ?? "–"}
          </span>
          <span className="text-sm text-muted-foreground/50 font-mono">/10</span>
        </div>
        <span
          className={`text-[11px] font-mono px-2 py-0.5 rounded border ${
            approved
              ? "border-emerald-500/20 bg-emerald-500/10 text-emerald-400"
              : "border-red-500/20 bg-red-500/10 text-red-400"
          }`}
        >
          {approved ? "✓ Approved" : "✕ Rejected"}
        </span>
      </div>
      {event.data.issues && event.data.issues.length > 0 && (
        <div>
          <SectionLabel>Issues</SectionLabel>
          <ul className="flex flex-col gap-2.5">
            {event.data.issues.map((issue, i) => (
              <li key={i} className="flex gap-2.5 text-sm text-muted-foreground/85 leading-relaxed">
                <span className="text-red-400/50 shrink-0 mt-px text-[11px] font-mono">✗</span>
                {issue}
              </li>
            ))}
          </ul>
        </div>
      )}
      {event.data.suggestions && event.data.suggestions.length > 0 && (
        <div className={event.data.issues && event.data.issues.length > 0 ? "border-t border-border/40 pt-4" : ""}>
          <SectionLabel>Suggestions</SectionLabel>
          <ul className="flex flex-col gap-2.5">
            {event.data.suggestions.map((s, i) => (
              <li key={i} className="flex gap-2.5 text-sm text-muted-foreground/85 leading-relaxed">
                <span className="shrink-0 mt-px text-[11px] font-mono text-rose-400/55">→</span>
                {s}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

// ── Event type config ──────────────────────────────────

const EVENT_CONFIG: Record<
  StreamEvent["type"],
  { label: string; dotBg: string; iconColor: string; subAccent: string }
> = {
  refinement: {
    label: "Idea Refined",
    dotBg: "bg-violet-500/10 border-violet-500/25",
    iconColor: "text-violet-400",
    subAccent: "text-violet-400/55",
  },
  decision: {
    label: "Decision",
    dotBg: "bg-violet-500/10 border-violet-500/25",
    iconColor: "text-violet-400",
    subAccent: "text-violet-400/55",
  },
  full_stack_strategy: {
    label: "Tech Stack",
    dotBg: "bg-emerald-500/10 border-emerald-500/25",
    iconColor: "text-emerald-400",
    subAccent: "text-emerald-400/55",
  },
  architecture: {
    label: "Architecture",
    dotBg: "bg-sky-500/10 border-sky-500/25",
    iconColor: "text-sky-400",
    subAccent: "text-sky-400/55",
  },
  critic_review: {
    label: "Critic Review",
    dotBg: "bg-amber-500/10 border-amber-500/25",
    iconColor: "text-amber-400",
    subAccent: "text-amber-400/55",
  },
  implementation_plan: {
    label: "Implementation Plan",
    dotBg: "bg-cyan-500/10 border-cyan-500/25",
    iconColor: "text-cyan-400",
    subAccent: "text-cyan-400/55",
  },
code_generation: {
    label: "Code Generated",
    dotBg: "bg-blue-500/10 border-blue-500/25",
    iconColor: "text-blue-400",
    subAccent: "text-blue-400/55",
  },
  consistency_fix: {
    label: "Consistency Check",
    dotBg: "bg-orange-500/10 border-orange-500/25",
    iconColor: "text-orange-400",
    subAccent: "text-orange-400/55",
  },
  code_review: {
    label: "Code Review",
    dotBg: "bg-rose-500/10 border-rose-500/25",
    iconColor: "text-rose-400",
    subAccent: "text-rose-400/55",
  },
};

// ── Timeline entry ─────────────────────────────────────

function TimelineEntry({ event, index }: { event: StreamEvent; index: number }) {
  const config = EVENT_CONFIG[event.type];

  const revisionBadge =
    event.type === "architecture" && event.revision > 1 ? (
      <span className="text-[10px] font-mono px-1.5 py-0.5 rounded border border-sky-500/20 bg-sky-500/5 text-sky-400/70">
        rev {event.revision}
      </span>
    ) : null;

  const label = config.label;

  return (
    <div className="flex gap-5">
      {/* Dot */}
      <div
        className={`w-[22px] h-[22px] rounded-full border flex items-center justify-center shrink-0 z-10 mt-0.5 ${config.dotBg}`}
      >
        <span className={`text-[8px] font-mono font-bold ${config.iconColor}`}>{index + 1}</span>
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 mb-4 flex-wrap">
          <span
            className={`text-[10px] font-mono font-semibold uppercase tracking-[0.12em] ${config.subAccent}`}
          >
            {label}
          </span>
          {revisionBadge}
        </div>

        {event.type === "refinement" && <RefinementCard event={event} />}
        {event.type === "decision" && <DecisionCard event={event} />}
        {event.type === "full_stack_strategy" && <FullStackStrategyCard event={event} />}
        {event.type === "architecture" && <ArchitectureCard event={event} />}
        {event.type === "critic_review" && <CriticReviewCard event={event} />}
        {event.type === "implementation_plan" && <ImplementationPlanCard event={event} />}
        {event.type === "code_generation" && <CodeGenerationCard event={event} />}
        {event.type === "consistency_fix" && <ConsistencyFixCard event={event} />}
        {event.type === "code_review" && <CodeReviewCard event={event} />}
      </div>
    </div>
  );
}

// ── Phase tracking ─────────────────────────────────────

interface PhaseMeta {
  plannedCount: number;
  done: boolean;
  actualCount?: number;
}

function PhaseGrid({
  phases,
  statuses,
  streaming,
}: {
  phases: Array<{ name: string; file_count: number }>;
  statuses: Record<string, PhaseMeta>;
  streaming: boolean;
}) {
  const doneCount = Object.values(statuses).filter((s) => s.done).length;
  const total = phases.length;

  return (
    <div className="flex flex-col gap-3">
      <p className="text-[10px] font-mono uppercase tracking-[0.12em] text-muted-foreground/50">
        Phases&nbsp;
        <span className="text-foreground/60">
          {doneCount}/{total}
        </span>
      </p>
      <div className="flex flex-col gap-1.5">
        {phases.map((phase) => {
          const meta = statuses[phase.name];
          const done = meta?.done ?? false;
          const count = done ? meta.actualCount : meta?.plannedCount ?? phase.file_count;
          const active = !done && streaming;

          return (
            <div
              key={phase.name}
              className={`relative overflow-hidden flex items-center justify-between gap-3 px-3 py-2 rounded border transition-colors ${
                done
                  ? "border-emerald-500/20 bg-emerald-500/5"
                  : active
                    ? "border-indigo-500/20 bg-indigo-500/5"
                    : "border-border/30 bg-transparent"
              }`}
            >
              {active && (
                <div className="pointer-events-none absolute inset-0 animate-shimmer bg-gradient-to-r from-transparent via-indigo-400/10 to-transparent" />
              )}
              <div className="flex items-center gap-2.5 min-w-0">
                {done ? (
                  <span className="text-[9px] font-mono text-emerald-400 shrink-0">✓</span>
                ) : active ? (
                  <span className="w-1.5 h-1.5 rounded-full bg-indigo-400/70 animate-pulse shrink-0" />
                ) : (
                  <span className="w-1.5 h-1.5 rounded-full bg-border/60 shrink-0" />
                )}
                <span
                  className={`text-[11px] font-mono truncate ${
                    done
                      ? "text-emerald-200/80"
                      : active
                        ? "text-foreground/80"
                        : "text-muted-foreground/50"
                  }`}
                >
                  {phase.name}
                </span>
              </div>
              <span
                className={`text-[10px] font-mono shrink-0 tabular-nums ${
                  done ? "text-emerald-400/60" : "text-muted-foreground/35"
                }`}
              >
                {done ? `${count}` : `~${count}`}
                <span className="text-[9px] ml-0.5">files</span>
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}

// ── Main page inner component ──────────────────────────

// ── Main page inner component ──────────────────────────

function GeneratePageInner() {
  const searchParams = useSearchParams();
  const idea = searchParams.get("idea") ?? "";

  const [events, setEvents] = useState<StreamEvent[]>([]);
  const [streamStatus, setStreamStatus] = useState<StreamStatus>("connecting");
  const [projectId, setProjectId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Phase tracking — populated when implementation_plan arrives, updated on phase_complete
  const [planPhases, setPlanPhases] = useState<Array<{ name: string; file_count: number }>>([]);
  const [phaseStatuses, setPhaseStatuses] = useState<Record<string, PhaseMeta>>({});

  const bottomRef = useRef<HTMLDivElement>(null);
  const hasStarted = useRef(false);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [events, phaseStatuses]);

  useEffect(() => {
    if (!idea || hasStarted.current) return;
    hasStarted.current = true;

    const run = async () => {
      setStreamStatus("connecting");

      // Connect directly to the backend to avoid Next.js proxy buffering/timeouts
      const backendUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

      let res: Response;
      try {
        res = await fetch(`${backendUrl}/generate/stream`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ idea }),
        });
      } catch (err) {
        setError(err instanceof Error ? err.message : "Connection failed");
        setStreamStatus("error");
        return;
      }

      if (!res.ok || !res.body) {
        setError("Stream failed to start");
        setStreamStatus("error");
        return;
      }

      setStreamStatus("streaming");

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      try {
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const parts = buffer.split("\n\n");
          buffer = parts.pop() ?? "";

          for (const part of parts) {
            const line = part.trim();
            if (!line.startsWith("data: ")) continue;
            const raw = line.slice(6);
            let parsed: Record<string, unknown>;
            try {
              parsed = JSON.parse(raw);
            } catch {
              continue;
            }

            const type = parsed.type as string;

            if (type === "done") {
              setProjectId(parsed.project_id as number);
              setStreamStatus("done");
            } else if (type === "error") {
              setError(parsed.message as string);
              setStreamStatus("error");
            } else if (type === "implementation_plan") {
              const phases = (parsed.data as Record<string, unknown>)?.phases as Array<{ name: string; file_count: number }> ?? [];
              setPlanPhases(phases);
              const initial: Record<string, PhaseMeta> = {};
              phases.forEach((p) => { initial[p.name] = { plannedCount: p.file_count, done: false }; });
              setPhaseStatuses(initial);
              setEvents((prev) => [...prev, parsed as unknown as StreamEvent]);
            } else if (type === "phase_complete") {
              const pc = parsed as unknown as PhaseCompleteEvent;
              if (pc.node === "sequential_phases") {
                // Sequential node runs phases 0+1 together — mark first two plan phases done
                setPlanPhases((prev) => {
                  const firstTwo = prev.slice(0, 2).map((p) => p.name);
                  setPhaseStatuses((s) => {
                    const next = { ...s };
                    firstTwo.forEach((name) => {
                      if (next[name]) next[name] = { ...next[name], done: true };
                    });
                    return next;
                  });
                  return prev;
                });
              } else {
                setPhaseStatuses((prev) => ({
                  ...prev,
                  [pc.phase_name]: {
                    ...(prev[pc.phase_name] ?? { plannedCount: pc.file_count }),
                    done: true,
                    actualCount: pc.file_count,
                  },
                }));
              }
            } else if (type !== "status") {
              setEvents((prev) => [...prev, parsed as unknown as StreamEvent]);
            }
          }
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : "Stream interrupted");
        setStreamStatus("error");
      }
    };

    run();
  }, [idea]);

  const statusColor =
    streamStatus === "done"
      ? "text-emerald-400"
      : streamStatus === "error"
        ? "text-red-400"
        : "text-amber-400 animate-pulse";

  const statusLabel =
    streamStatus === "connecting"
      ? "connecting"
      : streamStatus === "streaming"
        ? "generating"
        : streamStatus === "done"
          ? "complete"
          : "error";

  return (
    <div className="min-h-screen flex flex-col justify-center items-center">
      <div className="w-full max-w-2xl mx-auto p-4 flex-1 flex flex-col">
        {/* Nav */}
        <nav className="py-5 flex items-center justify-between border-b border-border">
          <Link
            href="/"
            className="flex items-center gap-1.5 text-xs text-muted-foreground/65 hover:text-foreground transition-colors group"
          >
            <svg
              width="12"
              height="12"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2.5"
              strokeLinecap="round"
              strokeLinejoin="round"
              className="group-hover:-translate-x-0.5 transition-transform"
            >
              <path d="M19 12H5m7-7-7 7 7 7" />
            </svg>
            Projects
          </Link>
        </nav>

        {/* Header */}
        <header className="pt-10 pb-8 border-b border-border">
          <h1 className="text-2xl font-semibold tracking-tight leading-tight mb-5">
            {idea || "Generating…"}
          </h1>

          <div className="flex items-center gap-2 flex-wrap text-sm">
            <span className={`text-[11px] font-mono ${statusColor}`}>
              ● {statusLabel}
            </span>
          </div>
        </header>

        {/* Timeline */}
        <main className="py-10 pb-24">
          <p className="text-[10px] font-mono uppercase tracking-[0.15em] text-muted-foreground/50 mb-10">
            Timeline · {events.length} {events.length === 1 ? "event" : "events"}
          </p>

          <div className="relative">
            {events.length > 1 && (
              <div className="absolute left-[11px] top-6 bottom-6 w-px bg-border/50" />
            )}

            <div className="flex flex-col gap-10">
              {events.map((event, i) => (
                <div key={`${event.type}-${i}`}>
                  <TimelineEntry event={event} index={i} />
                  {event.type === "implementation_plan" && planPhases.length > 0 && (
                    <div className="flex gap-5 mt-10">
                      <div className="w-[22px] h-[22px] rounded-full border border-indigo-500/25 bg-indigo-500/10 flex items-center justify-center shrink-0 z-10 mt-0.5">
                        <span className="text-[8px] font-mono font-bold text-indigo-400">⚡</span>
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="mb-4">
                          <span className="text-[10px] font-mono font-semibold uppercase tracking-[0.12em] text-indigo-400/55">
                            Code Generation
                          </span>
                        </div>
                        <PhaseGrid
                          phases={planPhases}
                          statuses={phaseStatuses}
                          streaming={streamStatus === "streaming"}
                        />
                      </div>
                    </div>
                  )}
                </div>
              ))}

              {/* Pulsing indicator while streaming */}
              {streamStatus === "streaming" && (
                <div className="flex gap-5">
                  <div className="w-[22px] h-[22px] rounded-full border border-border/40 bg-border/10 flex items-center justify-center shrink-0 z-10 mt-0.5 animate-pulse">
                    <span className="w-1.5 h-1.5 rounded-full bg-muted-foreground/40" />
                  </div>
                  <div className="flex-1 min-w-0 flex items-center">
                    <span className="text-[11px] font-mono text-muted-foreground/40 animate-pulse">
                      Processing…
                    </span>
                  </div>
                </div>
              )}

              {/* Done card */}
              {streamStatus === "done" && projectId != null && (
                <div className="flex gap-5">
                  <div className="w-[22px] h-[22px] rounded-full border border-emerald-500/25 bg-emerald-500/10 flex items-center justify-center shrink-0 z-10 mt-0.5">
                    <span className="text-[8px] font-mono font-bold text-emerald-400">✓</span>
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="mb-4">
                      <span className="text-[10px] font-mono font-semibold uppercase tracking-[0.12em] text-emerald-400/55">
                        Complete
                      </span>
                    </div>
                    <div className="flex items-center gap-3 flex-wrap">
                      <Link
                        href={`/projects/${projectId}`}
                        className="text-[11px] font-mono px-3 py-1.5 rounded border border-emerald-500/30 bg-emerald-500/5 text-emerald-400 hover:bg-emerald-500/10 hover:border-emerald-500/50 transition-colors"
                      >
                        View project →
                      </Link>
                      <a
                        href={`/api/projects/${projectId}/code/download`}
                        className="text-[11px] font-mono px-3 py-1.5 rounded border border-border/60 text-muted-foreground/60 hover:text-foreground hover:border-border transition-colors"
                      >
                        Download files
                      </a>
                    </div>
                  </div>
                </div>
              )}

              {/* Error card */}
              {streamStatus === "error" && (
                <div className="flex gap-5">
                  <div className="w-[22px] h-[22px] rounded-full border border-red-500/25 bg-red-500/10 flex items-center justify-center shrink-0 z-10 mt-0.5">
                    <span className="text-[8px] font-mono font-bold text-red-400">✗</span>
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="mb-4">
                      <span className="text-[10px] font-mono font-semibold uppercase tracking-[0.12em] text-red-400/55">
                        Error
                      </span>
                    </div>
                    <p className="text-sm text-red-400/80 leading-relaxed">
                      {error ?? "An unexpected error occurred."}
                    </p>
                  </div>
                </div>
              )}
            </div>
          </div>

          <div ref={bottomRef} />
        </main>
      </div>
    </div>
  );
}

// ── Default export with Suspense ───────────────────────

export default function GeneratePage() {
  return (
    <Suspense
      fallback={
        <div className="min-h-screen flex items-center justify-center">
          <span className="text-[11px] font-mono text-muted-foreground/40 animate-pulse">
            Loading…
          </span>
        </div>
      }
    >
      <GeneratePageInner />
    </Suspense>
  );
}
