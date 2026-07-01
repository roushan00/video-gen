// Mirrors of backend app/schemas/video.py — keep in sync
export type ProjectStatus =
  | "draft" | "scripting" | "storyboarding" | "pending_approval"
  | "rendering" | "assembling" | "completed" | "failed";

export type VisualType = "avatar" | "generative" | "broll";

export interface Project {
  id: string;
  title: string;
  kind: "marketing" | "training";
  status: ProjectStatus;
  script: string;
  target_duration_s: number;
  estimated_cost_usd: number;
  final_video_path: string;
  error: string;
  created_at: string;
}

export interface Scene {
  id: string;
  index: number;
  narration: string;
  visual_type: VisualType;
  visual_prompt: string;
  duration_s: number;
  status: "pending" | "rendering" | "rendered" | "failed";
  clip_path: string;
  error: string;
}
