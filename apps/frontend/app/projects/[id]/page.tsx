import Link from "next/link";
import { notFound } from "next/navigation";
import { getProject } from "../../lib/api";
import type {
  TimelineItem,
  DecisionItem,
  ArchitectureItem,
  CriticReviewItem,
  FullStackStrategyItem,
  ImplementationPlanItem,
  CodeReviewItem,
} from "../../lib/types";

type Props = { params: Promise<{ id: string }> };
type TypeConfig = (typeof TYPE_CONFIG)[keyof typeof TYPE_CONFIG];

export default async function ProjectPage({ params }: Props) {
  const { id } = await params;

  let project;
  try {
    project = await getProject(id);
  } catch {
    notFound();
  }

  const statusColor =
    project.status === "completed"
      ? "text-emerald-400"
      : project.status === "failed"
        ? "text-red-400"
        : "text-amber-400";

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
          <div className="flex items-center gap-3">
            <span className="text-[10px] font-mono text-muted-foreground/40 hidden sm:block truncate max-w-45">
              {project.thread_id}
            </span>
            {project.code_file_count != null && (
              <a
                href={`/api/projects/${project.id}/code/download`}
                className="flex items-center gap-1.5 text-[11px] font-mono px-2.5 py-1 rounded border border-border/60 text-muted-foreground/70 hover:text-foreground hover:border-border transition-colors"
              >
                <svg
                  width="11"
                  height="11"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >
                  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                  <polyline points="7 10 12 15 17 10" />
                  <line x1="12" y1="15" x2="12" y2="3" />
                </svg>
                {project.code_file_count} files
              </a>
            )}
          </div>
        </nav>

        {/* Header */}
        <header className="pt-10 pb-8 border-b border-border">
          <h1 className="text-2xl font-semibold tracking-tight leading-tight mb-5">
            {project.idea}
          </h1>

          {project.refined_idea && (
            <p className="text-sm text-muted-foreground/90 leading-relaxed border-l-2 border-border pl-4 mb-6">
              {project.refined_idea}
            </p>
          )}

          <div className="flex items-center gap-2 flex-wrap text-sm">
            <span className={`text-[11px] font-mono ${statusColor}`}>
              ● {project.status}
            </span>
            {project.target_audience && (
              <>
                <span className="text-muted-foreground/40">·</span>
                <span className="text-xs text-muted-foreground/75">
                  {project.target_audience}
                </span>
              </>
            )}
          </div>
        </header>

        {/* Timeline */}
        <main className="py-10 pb-24">
          <p className="text-[10px] font-mono uppercase tracking-[0.15em] text-muted-foreground/50 mb-10">
            Timeline · {project.timeline.length}{" "}
            {project.timeline.length === 1 ? "event" : "events"}
          </p>

          <div className="relative">
            {project.timeline.length > 1 && (
              <div className="absolute left-2.75 top-6 bottom-6 w-px bg-border/50" />
            )}

            <div className="flex flex-col gap-10">
              {project.timeline.map((item) => (
                <TimelineEntry
                  key={`${item.type}-${item.id}`}
                  item={item}
                />
              ))}
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}

// ── Type config ────────────────────────────────────────

const TYPE_CONFIG = {
  decision: {
    label: "Decision",
    dotBg: "bg-violet-500/10 border-violet-500/25",
    iconColor: "text-violet-400",
    subAccent: "text-violet-400/55",
    highlightBg: "border-l-violet-500/40 bg-violet-500/5",
    highlightText: "text-violet-200",
    tagClass:
      "border border-violet-500/20 bg-violet-500/5 text-violet-300 text-[11px] font-mono",
  },
  architecture: {
    label: "Architecture",
    dotBg: "bg-sky-500/10 border-sky-500/25",
    iconColor: "text-sky-400",
    subAccent: "text-sky-400/55",
    highlightBg: "border-l-sky-500/40 bg-sky-500/5",
    highlightText: "text-sky-200",
    tagClass:
      "border border-sky-500/20 bg-sky-500/5 text-sky-300 text-[11px] font-mono",
  },
  critic_review: {
    label: "Critic Review",
    dotBg: "bg-amber-500/10 border-amber-500/25",
    iconColor: "text-amber-400",
    subAccent: "text-amber-400/55",
    highlightBg: "border-l-amber-500/40 bg-amber-500/5",
    highlightText: "text-amber-200",
    tagClass:
      "border border-amber-500/20 bg-amber-500/5 text-amber-300 text-[11px] font-mono",
  },
  full_stack_strategy: {
    label: "Full Stack Strategy",
    dotBg: "bg-emerald-500/10 border-emerald-500/25",
    iconColor: "text-emerald-400",
    subAccent: "text-emerald-400/55",
    highlightBg: "border-l-emerald-500/40 bg-emerald-500/5",
    highlightText: "text-emerald-200",
    tagClass:
      "border border-emerald-500/20 bg-emerald-500/5 text-emerald-300 text-[11px] font-mono",
  },
  implementation_plan: {
    label: "Implementation Plan",
    dotBg: "bg-cyan-500/10 border-cyan-500/25",
    iconColor: "text-cyan-400",
    subAccent: "text-cyan-400/55",
    highlightBg: "border-l-cyan-500/40 bg-cyan-500/5",
    highlightText: "text-cyan-200",
    tagClass:
      "border border-cyan-500/20 bg-cyan-500/5 text-cyan-300 text-[11px] font-mono",
  },
  code_review: {
    label: "Code Review",
    dotBg: "bg-rose-500/10 border-rose-500/25",
    iconColor: "text-rose-400",
    subAccent: "text-rose-400/55",
    highlightBg: "border-l-rose-500/40 bg-rose-500/5",
    highlightText: "text-rose-200",
    tagClass:
      "border border-rose-500/20 bg-rose-500/5 text-rose-300 text-[11px] font-mono",
  },
} as const;

// ── Icons ──────────────────────────────────────────────

function ScaleIcon({ className }: { className?: string }) {
  return (
    <svg
      className={className}
      width="12"
      height="12"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z" />
      <path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z" />
      <path d="M7 21h10" />
      <path d="M12 3v18" />
      <path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2" />
    </svg>
  );
}

function LayersIcon({ className }: { className?: string }) {
  return (
    <svg
      className={className}
      width="12"
      height="12"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z" />
      <path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65" />
      <path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65" />
    </svg>
  );
}

function StarIcon({ className }: { className?: string }) {
  return (
    <svg
      className={className}
      width="12"
      height="12"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
    </svg>
  );
}

function StackIcon({ className }: { className?: string }) {
  return (
    <svg
      className={className}
      width="12"
      height="12"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M12 2 2 7l10 5 10-5-10-5Z" />
      <path d="m2 17 10 5 10-5" />
      <path d="m2 12 10 5 10-5" />
    </svg>
  );
}

function ListIcon({ className }: { className?: string }) {
  return (
    <svg
      className={className}
      width="12"
      height="12"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <line x1="8" y1="6" x2="21" y2="6" />
      <line x1="8" y1="12" x2="21" y2="12" />
      <line x1="8" y1="18" x2="21" y2="18" />
      <line x1="3" y1="6" x2="3.01" y2="6" />
      <line x1="3" y1="12" x2="3.01" y2="12" />
      <line x1="3" y1="18" x2="3.01" y2="18" />
    </svg>
  );
}

function CodeIcon({ className }: { className?: string }) {
  return (
    <svg
      className={className}
      width="12"
      height="12"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <polyline points="16 18 22 12 16 6" />
      <polyline points="8 6 2 12 8 18" />
    </svg>
  );
}

const TYPE_ICONS = {
  decision: ScaleIcon,
  architecture: LayersIcon,
  critic_review: StarIcon,
  full_stack_strategy: StackIcon,
  implementation_plan: ListIcon,
  code_review: CodeIcon,
} as const;

// ── Timeline entry ─────────────────────────────────────

function TimelineEntry({ item }: { item: TimelineItem }) {
  const config = TYPE_CONFIG[item.type];
  const Icon = TYPE_ICONS[item.type];
  const ts = new Date(item.timestamp).toLocaleString("en-US", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });

  return (
    <div className="flex gap-5">
      {/* Icon dot */}
      <div
        className={`w-5.5 h-5.5 rounded-full border flex items-center justify-center shrink-0 z-10 mt-0.5 ${config.dotBg}`}
      >
        <Icon className={config.iconColor} />
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 mb-4">
          <span
            className={`text-[10px] font-mono font-semibold uppercase tracking-[0.12em] ${config.subAccent}`}
          >
            {config.label}
          </span>
          <span className="text-muted-foreground/40 text-[10px]">·</span>
          <span className="text-[10px] font-mono text-muted-foreground/50">
            {ts}
          </span>
        </div>

        {item.type === "decision" && (
          <DecisionCard item={item} config={config} />
        )}
        {item.type === "architecture" && (
          <ArchitectureCard item={item} config={config} />
        )}
        {item.type === "critic_review" && (
          <CriticCard item={item} config={config} />
        )}
        {item.type === "full_stack_strategy" && (
          <FullStackStrategyCard item={item} config={config} />
        )}
        {item.type === "implementation_plan" && (
          <ImplementationPlanCard item={item} config={config} />
        )}
        {item.type === "code_review" && (
          <CodeReviewCard item={item} config={config} />
        )}
      </div>
    </div>
  );
}

// ── Shared tag component ───────────────────────────────

function Tag({ label, className }: { label: string; className: string }) {
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded ${className}`}>
      {label}
    </span>
  );
}

function SectionLabel({ children }: { children: React.ReactNode }) {
  return (
    <p className="text-[10px] font-mono uppercase tracking-[0.12em] text-muted-foreground/50 mb-2">
      {children}
    </p>
  );
}

// ── Decision ───────────────────────────────────────────

function DecisionCard({
  item,
  config,
}: {
  item: DecisionItem;
  config: TypeConfig;
}) {
  return (
    <div className="flex flex-col gap-5">
      <h3 className="text-sm font-medium leading-relaxed">{item.question}</h3>

      {item.final_decision && (
        <div
          className={`rounded-md border-l-2 px-4 py-3 ${config.highlightBg}`}
        >
          <SectionLabel>Chosen</SectionLabel>
          <p
            className={`text-sm font-medium leading-relaxed ${config.highlightText}`}
          >
            {item.final_decision}
          </p>
        </div>
      )}

      {item.reasoning && (
        <p className="text-sm text-muted-foreground/90 leading-relaxed">
          {item.reasoning}
        </p>
      )}

      {item.options_considered && item.options_considered.length > 0 && (
        <div>
          <SectionLabel>Options considered</SectionLabel>
          <div className="flex flex-wrap gap-1.5">
            {item.options_considered.map((opt, i) => (
              <Tag key={i} label={opt} className={config.tagClass} />
            ))}
          </div>
        </div>
      )}

      {item.tradeoffs && item.tradeoffs.length > 0 && (
        <div>
          <SectionLabel>Tradeoffs</SectionLabel>
          <div className="flex flex-wrap gap-1.5">
            {item.tradeoffs.map((t, i) => (
              <Tag
                key={i}
                label={t}
                className="border border-border/60 text-muted-foreground/80 text-[11px]"
              />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// ── Architecture ───────────────────────────────────────

function ArchitectureCard({
  item,
  config,
}: {
  item: ArchitectureItem;
  config: TypeConfig;
}) {
  const techStack = item.tech_stack
    ? Array.isArray(item.tech_stack)
      ? item.tech_stack
      : Object.keys(item.tech_stack)
    : [];

  return (
    <div className="flex flex-col gap-5">
      {item.overview && (
        <p className="text-sm text-muted-foreground/90 leading-relaxed">
          {item.overview}
        </p>
      )}

      {techStack.length > 0 && (
        <div className="flex flex-wrap gap-1.5">
          {techStack.map((tech, i) => (
            <Tag key={i} label={tech} className={config.tagClass} />
          ))}
        </div>
      )}

      {item.data_model_summary && (
        <div className="border-t border-border/40 pt-5">
          <SectionLabel>Data model</SectionLabel>
          <p className="text-sm text-muted-foreground/90 leading-relaxed">
            {item.data_model_summary}
          </p>
        </div>
      )}

      {item.scalability_notes && (
        <div className="border-t border-border/40 pt-5">
          <SectionLabel>Scalability</SectionLabel>
          <p className="text-sm text-muted-foreground/90 leading-relaxed">
            {item.scalability_notes}
          </p>
        </div>
      )}
    </div>
  );
}

// ── Full Stack Strategy ────────────────────────────────

function FullStackStrategyCard({
  item,
  config,
}: {
  item: FullStackStrategyItem;
  config: TypeConfig;
}) {
  const stack = [
    { label: "Frontend", value: item.frontend },
    { label: "Backend", value: item.backend },
    { label: "Database", value: item.database },
  ].filter((s) => s.value);

  return (
    <div className="flex flex-col gap-5">
      {stack.length > 0 && (
        <div className="flex flex-col gap-2">
          {stack.map(({ label, value }) => (
            <div key={label} className={`rounded-md border-l-2 px-4 py-3 ${config.highlightBg}`}>
              <SectionLabel>{label}</SectionLabel>
              <p className={`text-sm font-medium leading-relaxed ${config.highlightText}`}>
                {value}
              </p>
            </div>
          ))}
        </div>
      )}

      {item.reasoning && (
        <p className="text-sm text-muted-foreground/90 leading-relaxed">
          {item.reasoning}
        </p>
      )}

      {item.recommended_for_this_project && (
        <div className="border-t border-border/40 pt-5">
          <SectionLabel>Why this fits</SectionLabel>
          <p className="text-sm text-muted-foreground/90 leading-relaxed">
            {item.recommended_for_this_project}
          </p>
        </div>
      )}

      {item.key_advantages && item.key_advantages.length > 0 && (
        <div>
          <SectionLabel>Advantages</SectionLabel>
          <ul className="flex flex-col gap-2.5">
            {item.key_advantages.map((a, i) => (
              <li key={i} className="flex gap-2.5 text-sm text-muted-foreground/85 leading-relaxed">
                <span className={`shrink-0 mt-px text-[11px] font-mono ${config.subAccent}`}>+</span>
                {a}
              </li>
            ))}
          </ul>
        </div>
      )}

      {item.potential_drawbacks && item.potential_drawbacks.length > 0 && (
        <div className="border-t border-border/40 pt-5">
          <SectionLabel>Drawbacks</SectionLabel>
          <ul className="flex flex-col gap-2.5">
            {item.potential_drawbacks.map((d, i) => (
              <li key={i} className="flex gap-2.5 text-sm text-muted-foreground/85 leading-relaxed">
                <span className="text-red-400/50 shrink-0 mt-px text-[11px] font-mono">−</span>
                {d}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

// ── Implementation Plan ────────────────────────────────

function ImplementationPlanCard({
  item,
  config,
}: {
  item: ImplementationPlanItem;
  config: TypeConfig;
}) {
  return (
    <div className="flex flex-col gap-5">
      <div className="flex items-center gap-3">
        {item.total_files_estimate != null && (
          <span className="text-sm text-muted-foreground/70">
            <span className="text-2xl font-bold font-mono tracking-tighter text-foreground leading-none">
              {item.total_files_estimate}
            </span>{" "}
            files estimated
          </span>
        )}
      </div>

      {item.phases && item.phases.length > 0 && (
        <div className="flex flex-col gap-2">
          <SectionLabel>Phases</SectionLabel>
          {item.phases.map((phase, i) => (
            <div
              key={i}
              className={`rounded-md border-l-2 px-4 py-3 ${config.highlightBg}`}
            >
              <div className="flex items-center justify-between gap-2 mb-1">
                <span className={`text-[11px] font-mono font-semibold ${config.highlightText}`}>
                  {i + 1}. {phase.name}
                </span>
                <span className="text-[10px] font-mono text-muted-foreground/50 shrink-0">
                  {phase.file_count} {phase.file_count === 1 ? "file" : "files"}
                </span>
              </div>
              <p className="text-xs text-muted-foreground/75 leading-relaxed">
                {phase.goal}
              </p>
            </div>
          ))}
        </div>
      )}

      {item.setup_instructions && (
        <div className="border-t border-border/40 pt-5">
          <SectionLabel>Setup</SectionLabel>
          <p className="text-sm text-muted-foreground/90 leading-relaxed">
            {item.setup_instructions}
          </p>
        </div>
      )}

      {item.next_steps && item.next_steps.length > 0 && (
        <div className="border-t border-border/40 pt-5">
          <SectionLabel>Next steps</SectionLabel>
          <ul className="flex flex-col gap-2">
            {item.next_steps.map((step, i) => (
              <li key={i} className="flex gap-2.5 text-sm text-muted-foreground/85 leading-relaxed">
                <span className={`shrink-0 mt-px text-[11px] font-mono ${config.subAccent}`}>
                  {i + 1}.
                </span>
                {step}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

// ── Code Review ────────────────────────────────────────

function CodeReviewCard({
  item,
  config,
}: {
  item: CodeReviewItem;
  config: TypeConfig;
}) {
  const approved = item.approved;

  return (
    <div className="flex flex-col gap-5">
      <div className="flex items-center gap-3">
        <div className="flex items-baseline gap-0.5">
          <span className="text-3xl font-bold font-mono tracking-tighter leading-none">
            {item.overall_score ?? "–"}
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

      {item.issues && item.issues.length > 0 && (
        <div>
          <SectionLabel>Issues</SectionLabel>
          <ul className="flex flex-col gap-2.5">
            {item.issues.map((issue, i) => (
              <li key={i} className="flex gap-2.5 text-sm text-muted-foreground/85 leading-relaxed">
                <span className="text-red-400/50 shrink-0 mt-px text-[11px] font-mono">✗</span>
                {issue}
              </li>
            ))}
          </ul>
        </div>
      )}

      {item.suggestions && item.suggestions.length > 0 && (
        <div className={item.issues && item.issues.length > 0 ? "border-t border-border/40 pt-5" : ""}>
          <SectionLabel>Suggestions</SectionLabel>
          <ul className="flex flex-col gap-2.5">
            {item.suggestions.map((s, i) => (
              <li key={i} className="flex gap-2.5 text-sm text-muted-foreground/85 leading-relaxed">
                <span className={`shrink-0 mt-px text-[11px] font-mono ${config.subAccent}`}>→</span>
                {s}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

// ── Critic ─────────────────────────────────────────────

function CriticCard({
  item,
  config,
}: {
  item: CriticReviewItem;
  config: TypeConfig;
}) {
  const approved = item.approved;

  return (
    <div className="flex flex-col gap-5">
      <div className="flex items-center gap-3">
        <div className="flex items-baseline gap-0.5">
          <span className="text-3xl font-bold font-mono tracking-tighter leading-none">
            {item.overall_score ?? "–"}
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

      {item.issues && item.issues.length > 0 && (
        <div>
          <SectionLabel>Issues</SectionLabel>
          <ul className="flex flex-col gap-2.5">
            {item.issues.map((issue, i) => (
              <li
                key={i}
                className="flex gap-2.5 text-sm text-muted-foreground/85 leading-relaxed"
              >
                <span className="text-red-400/50 shrink-0 mt-px text-[11px] font-mono">
                  ✗
                </span>
                {issue}
              </li>
            ))}
          </ul>
        </div>
      )}

      {item.suggestions && item.suggestions.length > 0 && (
        <div
          className={
            item.issues && item.issues.length > 0
              ? "border-t border-border/40 pt-5"
              : ""
          }
        >
          <SectionLabel>Suggestions</SectionLabel>
          <ul className="flex flex-col gap-2.5">
            {item.suggestions.map((s, i) => (
              <li
                key={i}
                className="flex gap-2.5 text-sm text-muted-foreground/85 leading-relaxed"
              >
                <span className={`shrink-0 mt-px text-[11px] font-mono ${config.subAccent}`}>
                  →
                </span>
                {s}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
