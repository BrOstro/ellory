"use client";

import { useActionState } from "react";
import { generateProject } from "../lib/actions";

export default function GenerateForm() {
  const [, formAction, isPending] = useActionState(generateProject, undefined);

  return (
    <form action={formAction}>
      <div className="relative">
        <textarea
          name="idea"
          rows={2}
          disabled={isPending}
          placeholder="Describe your idea…"
          className="w-full resize-none bg-transparent text-sm text-foreground placeholder:text-muted-foreground/30 focus:outline-none leading-relaxed pr-24 disabled:opacity-40"
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              e.currentTarget.form?.requestSubmit();
            }
          }}
        />
        <div className="absolute right-0 bottom-0 flex items-center gap-2">
          {isPending && (
            <span className="text-[10px] font-mono text-muted-foreground/40 animate-pulse">
              generating…
            </span>
          )}
          <button
            type="submit"
            disabled={isPending}
            className="text-[11px] font-mono px-3 py-1.5 rounded border border-border/60 text-muted-foreground/60 hover:text-foreground hover:border-border transition-colors disabled:opacity-30 disabled:cursor-not-allowed"
          >
            {isPending ? "…" : "Generate ↵"}
          </button>
        </div>
      </div>
    </form>
  );
}
