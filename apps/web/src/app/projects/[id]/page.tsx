"use client";

import { use, useState } from "react";

import { useApprove, useEditScene, useProject, useRetry, useScenes } from "@/hooks/use-projects";
import { env } from "@/lib/env";
import type { Scene } from "@/types/video";

function SceneCard({ scene, projectId, editable }: {
  scene: Scene; projectId: string; editable: boolean;
}) {
  const edit = useEditScene(projectId);
  const [narration, setNarration] = useState(scene.narration);
  const [prompt, setPrompt] = useState(scene.visual_prompt);
  const dirty = narration !== scene.narration || prompt !== scene.visual_prompt;

  return (
    <div className="rounded-lg border bg-white p-4 space-y-2">
      <div className="flex justify-between text-xs text-gray-500">
        <span>Scene {scene.index + 1} · {scene.visual_type} · ~{Math.round(scene.duration_s)}s</span>
        <span className={scene.status === "failed" ? "text-red-600" : ""}>{scene.status}</span>
      </div>
      <textarea
        className="w-full border rounded p-2 text-sm"
        value={narration}
        disabled={!editable}
        onChange={(e) => setNarration(e.target.value)}
        aria-label="Narration"
      />
      <input
        className="w-full border rounded p-2 text-xs text-gray-600"
        value={prompt}
        disabled={!editable}
        onChange={(e) => setPrompt(e.target.value)}
        aria-label="Visual prompt"
      />
      {scene.error && <p className="text-xs text-red-600">{scene.error}</p>}
      {editable && dirty && (
        <button
          className="px-3 py-1 rounded bg-gray-800 text-white text-xs"
          onClick={() => edit.mutate({ sceneId: scene.id, narration, visual_prompt: prompt })}
        >
          Save scene
        </button>
      )}
    </div>
  );
}

export default function ProjectPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const { data: project } = useProject(id);
  const { data: scenes } = useScenes(id);
  const approve = useApprove(id);
  const retry = useRetry(id);
  const editable = project?.status === "pending_approval";

  return (
    <main className="max-w-3xl mx-auto p-8 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-lg font-semibold">{project?.title}</h1>
        <span className="text-sm text-gray-600">
          {project?.status.replace("_", " ")} · est. ${project?.estimated_cost_usd.toFixed(2)}
        </span>
      </div>

      {project?.status === "completed" && project.final_video_path && (
        <video controls className="w-full rounded-lg border bg-black"
               src={`${env.NEXT_PUBLIC_API_URL}/media/${project.final_video_path}`} />
      )}
      {project?.status === "failed" && (
        <div className="rounded-lg border border-red-300 bg-red-50 p-3 text-sm text-red-800 flex justify-between">
          <span>{project.error}</span>
          <button className="underline" onClick={() => retry.mutate()}>Retry failed scenes</button>
        </div>
      )}
      {editable && (
        <button
          className="w-full py-2 rounded bg-green-600 text-white text-sm disabled:opacity-50"
          disabled={approve.isPending}
          onClick={() => approve.mutate()}
        >
          Approve storyboard & render (est. ${project?.estimated_cost_usd.toFixed(2)})
        </button>
      )}

      <section className="space-y-3">
        {scenes?.map((s) => (
          <SceneCard key={s.id} scene={s} projectId={id} editable={!!editable} />
        ))}
      </section>
    </main>
  );
}
