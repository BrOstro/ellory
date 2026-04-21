import type { ProjectDetail, ProjectSummary } from "./types";

const API_URL = process.env.API_URL ?? "http://localhost:8000";

export async function getProjects(): Promise<ProjectSummary[]> {
  const res = await fetch(`${API_URL}/projects`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch projects");
  const data = await res.json();
  return data.projects;
}

export async function getProject(id: string): Promise<ProjectDetail> {
  const res = await fetch(`${API_URL}/projects/${id}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Failed to fetch project ${id}`);
  return res.json();
}
