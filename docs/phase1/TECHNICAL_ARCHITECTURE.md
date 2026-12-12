# TECHNICAL_ARCHITECTURE.md

v0.1 · 11 Dec 2026 · Design only; **no code has been written yet** (no repository is attached to this project).

## 1. Goals
Provider-independent, idempotent, resumable episode pipeline with human approval gates, cost caps, full asset provenance, and the ability to regenerate a single song, shot, thumbnail or translation without re-running the episode.

## 2. Stack
| Concern | Choice | Why |
|---|---|---|
| Language | Python 3.12 | AI SDKs, FFmpeg tooling |
| API + dashboard backend | FastAPI | typed, async, OpenAPI |
| Dashboard UI | Server-rendered (Jinja + HTMX) for MVP; React later if needed | fastest to ship, few moving parts |
| Database | PostgreSQL 16 | metadata, jobs, costs, provenance |
| Job queue | Postgres-backed queue (e.g. Procrastinate) for MVP | one less service; upgrade to Temporal if workflows grow |
| Object storage | S3-compatible (MinIO locally; R2/S3/GCS in prod) | media assets, content-addressed keys |
| Media | FFmpeg (+ ffmpeg-normalize / EBU R128 loudness), Pillow | assembly, subtitles burn-in for Shorts, loudness |
| Secrets | `.env` locally; cloud secret manager in prod | never in DB or logs |
| Logging | structlog JSON → stdout; OpenTelemetry later | traceable per job |
| Tests | pytest, provider fakes, golden-file media tests | no paid calls in CI |
| Deploy | Docker Compose (MVP) on one VM | cheap, simple |

## 3. Core data model (simplified)
- `series`, `episode` (state machine: idea → concept_scored → scripted → music_ready → storyboarded → assets_ready → animated → edited → qa_passed → human_approved → scheduled → published)
- `concept` (5 per episode, scores)
- `song` (lyrics, chords, tempo, key, versions, stems)
- `shot` (episode_id, index, start/end time, prompt, character_refs, camera, status)
- `asset` (content hash, type, storage key, provenance JSON, approval status)
- `character`, `character_ref_sheet` (versioned)
- `job` (type, input hash, status, attempts, provider, cost, logs) — **idempotency key = hash(type + inputs + provider + model version)**
- `cost_ledger` (job_id, provider, units, unit_price, amount, currency, at)
- `qa_review` (episode_id, automated_scores, human_scores, hard_block_flags, reviewer, decision)
- `localization` (episode_id, language, lyrics, vocal asset, subtitle asset, status)
- `publication` (episode_id, platform, video_id, privacy, publish_at, mfk flag, ai_disclosure flag)
- `metric_snapshot` (aggregate analytics by video/day)

## 4. Provider adapter layer
```python
class VideoGen(Protocol):
    def generate(self, req: VideoRequest) -> ProviderJob: ...
    def poll(self, job: ProviderJob) -> VideoResult | Pending: ...
    def estimate_cost(self, req: VideoRequest) -> Money: ...
```
Same pattern for `ImageGen`, `MusicGen`, `VoiceGen`, `LipSync`, `LLM`, `Publisher`, `Analytics`. Each adapter declares capabilities (max duration, aspect ratios, reference-image support) and a terms record id. Config chooses provider per stage; a `FakeProvider` exists for every interface for tests and dry runs. **Only real, documented endpoints are implemented; anything unverified stays a stub.**

## 5. Agents
Each "agent" is a stage worker = LLM prompt template + tools + schema-validated JSON output + checks. All read the shared **brand knowledge base** (this Phase 1 folder, versioned) and the asset catalogue.
1 Market Research · 2 Content Strategy · 3 Songwriting · 4 Music Production · 5 Character Design · 6 Storyboard · 7 Animation · 8 Video Editing · 9 Localization · 10 QA · 11 Child Safety · 12 Publishing · 13 Analytics.
Agents propose; gates decide. The Child Safety and QA agents can only block or flag, never approve publication.

## 6. Reliability
- Retries with exponential backoff, max attempts per job, dead-letter state shown on dashboard.
- Idempotent jobs: same key → reuse stored output, no second charge.
- Budget guard: before every paid call, check per-episode, daily and monthly caps; on breach, pause and alert.
- Partial regeneration: invalidate one `shot`/`song`/`thumbnail`/`localization` and only downstream dependents rebuild (DAG of assets).

## 7. Dashboard (MVP pages)
Calendar · Production jobs (live) · Approval queue (watch, score, approve/reject with notes) · Failed jobs · Episode detail (shots grid with regenerate buttons) · Character library · Song library · Video library · Costs (per episode, per provider, month to date vs caps) · Publishing status · Metrics (when connected).
Single-owner login for MVP (no child accounts, no public access).

## 8. Publishing integration
YouTube Data API v3 via owner OAuth; upload as **private**, set MFK, AI disclosure, captions, playlist; scheduling only after a human approval record exists. Field names and quota costs re-checked at build time.

## 9. Security & privacy
Least-privilege API keys, per-provider spend caps set on the provider side too, audit log of approvals and publishes, no child data stored.

## 10. Repo layout (proposed)
```
studio/
  app/ (fastapi, dashboard templates)
  pipeline/ (stages, dag, state machine)
  providers/ (video, image, music, voice, lipsync, llm, youtube) + fakes
  agents/ (prompts, schemas)
  media/ (ffmpeg assembly, loudness, flash check, subtitles)
  kb/ (brand knowledge base = Phase 1 docs)
  tests/
  docker-compose.yml
```
