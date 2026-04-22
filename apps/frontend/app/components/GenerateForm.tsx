"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

export default function GenerateForm() {
  const router = useRouter();
  const [value, setValue] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = value.trim();
    if (!trimmed) return;
    router.push(`/generate?idea=${encodeURIComponent(trimmed)}`);
  };

  return (
    <form onSubmit={handleSubmit}>
      <div className="relative">
        <textarea
          value={value}
          onChange={(e) => setValue(e.target.value)}
          rows={2}
          placeholder="Describe your idea…"
          autoComplete="off"
          className="w-full resize-none bg-transparent text-sm text-foreground placeholder:text-muted-foreground/30 focus:outline-none leading-relaxed pr-24"
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              e.currentTarget.form?.requestSubmit();
            }
          }}
          suppressHydrationWarning
        />
        <div className="absolute right-0 bottom-0 flex items-center gap-2">
          <button
            type="submit"
            disabled={!value.trim()}
            className="text-[11px] font-mono px-3 py-1.5 rounded border border-border/60 text-muted-foreground/60 hover:text-foreground hover:border-border transition-colors disabled:opacity-30 disabled:cursor-not-allowed"
            suppressHydrationWarning
          >
            Generate ↵
          </button>
        </div>
      </div>
    </form>
  );
}
