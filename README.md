# Video Gen — AI Video Pipeline (Marketing & Training)

Brief or script in → storyboard → **human approval gate** → scene-by-scene render
through pluggable providers → FFmpeg assembly with burned captions → finished MP4.
Hybrid composer: every scene independently chooses avatar (Synthesia/HeyGen-style),
generative (Runway/Sora-style), or stock b-roll. Built on the AI Dev OS standards.

## Pipeline

```
POST /projects {brief|script, kind, target_duration}
 → LLM writes script (skipped if you provided one)
 → LLM storyboards: scenes[{narration, visual_type, visual_prompt, duration}]
 → PENDING_APPROVAL: edit scenes in the dashboard, see cost estimate
 → approve (budget cap enforced server-side: default $100/project)
 → scenes render IN PARALLEL (Celery chord): TTS → visual → mux
 → assemble: concat + SRT captions burned from exact TTS timings (+ music duck)
 → COMPLETED: watch in dashboard, file served at /media
```

Failed scene? Only that scene re-renders (`/retry`) — render spend is protected
at every step: approval gate, budget cap, per-scene retry, cost rates in config.

## Quick start (zero API keys — produces a REAL playable MP4)

Fake providers render actual clips with FFmpeg (colored scene cards + correctly
timed silent narration), so the full pipeline runs end-to-end locally:

```bash
cp apps/api/.env.example apps/api/.env
make dev && make tables
make web        # dashboard on :3000
```

Dashboard → New video → paste a brief → watch it storyboard → tweak scenes →
Approve → ~30s later a captioned MP4 plays in the browser.

## Going live
| Provider | Role | Env |
|---|---|---|
| Anthropic | script + storyboard | ANTHROPIC_API_KEY |
| ElevenLabs | narration TTS | ELEVENLABS_API_KEY |
| HeyGen | avatar scenes | HEYGEN_API_KEY (implement stub vs current docs) |
| Runway | generative scenes | RUNWAY_API_KEY (implement stub vs current docs) |
| Pexels | b-roll scenes | PEXELS_API_KEY (works as written) |

Set `INTEGRATION_MODE=live`. Avatar/generative live classes are intentionally
thin stubs — verify current API shapes before implementing (they change often).

## Layout
```
apps/api   FastAPI + Celery — app/{api,core,models,schemas,services,providers,db,workers}
apps/web   Next.js: create → storyboard editor → approval (with cost) → player
docs/      design doc — read docs/design/001-video-pipeline-architecture.md first
```

## Before production
S3 + CloudFront for media (local disk v1) · Alembic migrations · auth ·
brand kits (fonts/colors/logo overlays) · music library + licensing · multi-voice
casting · webhook callbacks for provider async renders · render farm autoscaling
(KEDA on queue depth).
