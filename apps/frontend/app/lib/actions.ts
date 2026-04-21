"use server";

import { redirect } from "next/navigation";

export async function generateProject(_prev: void | undefined, formData: FormData) {
  const idea = formData.get("idea") as string;
  if (!idea?.trim()) return;

  const res = await fetch("http://localhost:8000/generate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ idea: idea.trim() }),
  });

  if (!res.ok) throw new Error("Generate failed");
  const data = await res.json();
  redirect(`/projects/${data.project_id}`);
}
