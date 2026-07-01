# Design: AI Video Generation Pipeline

## Problem
Turn a marketing brief or a finished script into a delivered video — storyboarded
by an LLM, rendered scene-by-scene through pluggable providers (avatar talking-head,
generative text-to-video, or TTS + b-roll), assembled with captions and music by
FFmpeg. Human approves the storyboard BEFORE render credits are spent.

## Scale & cost assumptions
- v1: ≤ 100 videos/day; render time minutes, not seconds → fully async pipeline
- Provider rendering is the dominant cost (avatar ~$0.20/s, generative ~$0.50/s)
  → the approval gate + cost estimate exist to protect the budget
- Assembly (FFmpeg) is cheap → run on our own workers

## Architecture (modular monolith: FastAPI + Celery, Postgres, Redis)
```
POST /projects {brief | script, kind, target_duration}
   │ generate_script (LLM — skipped if script provided)
   ▼
generate_storyboard (LLM structured output)
   scenes: [{narration, visual_type: avatar|generative|broll,
             visual_prompt, duration_s}]
   ▼
PENDING_APPROVAL ── dashboard: edit narration/prompts/visual types,
   │                see per-scene + total cost estimate, approve
   ▼ approve
render_scene × N  (Celery group — parallel)
   each: TTS narration → visual via provider → FFmpeg mux (audio+video)
   ▼ chord callback
assemble_video: concat scenes → burn SRT captions → mix music → final.mp4
   ▼
COMPLETED → served from /media (S3+CloudFront in prod)
```

## Provider abstraction (no vendor lock-in)
- `TtsProvider` (ElevenLabs live) · `VisualProvider` per type:
  avatar (HeyGen-style), generative (Runway-style), broll (Pexels stock)
- **Fakes render REAL clips via FFmpeg** (colored background + wrapped text +
  silent narration-length audio) → the full pipeline produces an actual playable
  MP4 locally with zero API keys. Demos, tests, and CI all exercise the real
  assembly path.

## State machines
Project: draft → scripting → storyboarding → pending_approval → rendering →
assembling → completed | failed (retry → rendering)
Scene: pending → rendering → rendered | failed

## Key decisions
1. Storyboard approval gate (chosen) — render spend is irreversible; script/
   storyboard edits are free.
2. Scene-level parallelism + scene-level retry: one failed scene re-renders alone,
   not the whole video.
3. Captions from narration timings (we know TTS durations exactly) — no ASR pass.
4. Cost estimator runs at storyboard time from per-provider rates in config.
5. Media on local disk v1 behind a StaticFiles mount; S3 swap documented.

## Failure modes
- Provider render fails → scene.failed, project stays rendering; retry endpoint
  re-runs only failed scenes
- LLM storyboard invalid → structured-output validation + one repair retry (core/llm)
- FFmpeg error → assembling → failed with stderr tail persisted for debugging
- Budget: per-project hard cap (config) — storyboard exceeding it cannot be approved
