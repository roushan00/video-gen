"use client";

import Link from "next/link";
import { useState } from "react";

import { useCreateProject, useProjects } from "@/hooks/use-projects";

const STATUS_COLOR: Record<string, string> = {
  pending_approval: "bg-orange-100 text-orange-800",
  rendering: "bg-yellow-100 text-yellow-800",
  assembling: "bg-yellow-100 text-yellow-800",
  completed: "bg-green-100 text-green-800",
  failed: "bg-red-100 text-red-800",
};

export default function ProjectsPage() {
  const { data: projects } = useProjects();
  const create = useCreateProject();
  const [title, setTitle] = useState("");
  const [kind, setKind] = useState("marketing");
  const [mode, setMode] = useState<"brief" | "script">("brief");
  const [text, setText] = useState("");

  return (
    <main className="max-w-4xl mx-auto p-8 space-y-8">
      <section className="rounded-lg border bg-white p-4 space-y-3">
        <h1 className="text-lg font-semibold">New video</h1>
        <div className="flex gap-2">
          <input
            className="flex-1 border rounded p-2 text-sm"
            placeholder="Title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
          />
          <select className="border rounded p-2 text-sm" value={kind}
                  onChange={(e) => setKind(e.target.value)}>
            <option value="marketing">Marketing</option>
            <option value="training">Training</option>
          </select>
          <select className="border rounded p-2 text-sm" value={mode}
                  onChange={(e) => setMode(e.target.value as "brief" | "script")}>
            <option value="brief">From brief (AI writes script)</option>
            <option value="script">From my script</option>
          </select>
        </div>
        <textarea
          className="w-full border rounded p-2 text-sm min-h-28"
          placeholder={mode === "brief" ? "Describe the video you want…" : "Paste your script…"}
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
        <button
          className="px-4 py-2 rounded bg-blue-600 text-white text-sm disabled:opacity-50"
          disabled={create.isPending || !title || !text}
          onClick={() =>
            create.mutate(
              { title, kind, [mode]: text, target_duration_s: 60 },
              { onSuccess: () => { setTitle(""); setText(""); } },
            )
          }
        >
          Create & storyboard
        </button>
      </section>

      <section className="space-y-2">
        <h2 className="text-lg font-semibold">Projects</h2>
        {projects?.map((p) => (
          <Link key={p.id} href={`/projects/${p.id}`}
                className="block rounded-lg border bg-white p-3 hover:border-gray-400">
            <div className="flex justify-between items-center">
              <span className="font-medium text-sm">{p.title}</span>
              <span className={`px-2 py-0.5 rounded text-xs ${STATUS_COLOR[p.status] ?? "bg-gray-100 text-gray-700"}`}>
                {p.status.replace("_", " ")}
              </span>
            </div>
            <p className="text-xs text-gray-500 mt-1">
              {p.kind} · est. ${p.estimated_cost_usd.toFixed(2)}
            </p>
          </Link>
        ))}
      </section>
    </main>
  );
}
