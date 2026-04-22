import { NextResponse } from "next/server";

const API_URL = process.env.API_URL ?? "http://localhost:8000";

export async function GET(
  _request: Request,
  { params }: { params: Promise<{ id: string }> }
) {
  const { id } = await params;

  const res = await fetch(`${API_URL}/projects/${id}/code/download`);

  if (!res.ok) {
    return NextResponse.json(
      { error: "No generated code found for this project" },
      { status: res.status }
    );
  }

  const blob = await res.blob();
  const contentDisposition =
    res.headers.get("Content-Disposition") ??
    `attachment; filename="ellory_project.zip"`;

  return new NextResponse(blob, {
    headers: {
      "Content-Type": "application/zip",
      "Content-Disposition": contentDisposition,
    },
  });
}
