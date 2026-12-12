# IMPLEMENTATION_ROADMAP.md

v0.1 · 11 Dec 2026 · Durations are estimates [A].

## Phase 1 · Brand discovery — **drafted (this folder)**
Done: market research with sources, positioning, 30+ names screened (24 listed) with .com checks, top 3, character bible (text), visual identity, music direction, 3 pilot concepts with original lyrics, cost model, provider comparison, safety and copyright policies, pipeline, 30-day calendar, architecture.
Open, needs owner: **choose the brand name**; manual handle check; approve trademark search budget; approve Phase 2 tool purchases.

## Phase 2 · Pilot production (2–4 weeks)
1. Owner approves: brand name (or keep working title), one music tool, one video API with spend cap, one voice tool; Phase 2 budget cap (suggested ≤ $300 compute + human time).
2. Character reference sheets: AI drafts → human artist correction → approved v1 sheets.
3. Provider bake-off: 6 identical shots on 2 video providers; pick by cost per approved second and consistency.
4. Produce Pilot 1 end-to-end by hand-driven scripts (record every step, time and cost).
5. Produce Pilots 2 and 3 with the learnings.
6. QA with the 100-point rubric + 5–10 parent panel (adults only).
7. Report: real cost per episode, hours, failure points, go/no-go for MVP.

## Phase 3 · Production MVP (3–5 weeks of build)
Needs: a GitHub repository attached to this project (owner to approve), cloud/VM decision.
Build order:
1. Repo skeleton, Docker Compose (Postgres, MinIO, app, worker), CI with fakes.
2. Data model + state machine + job queue with idempotency and cost guard.
3. Provider adapters for the two winning providers + LLM + fakes.
4. Stages 2–9 (ideation → editing) with FFmpeg assembly, loudness and flash checks.
5. Dashboard: approval queue, episode detail with per-asset regenerate, costs.
6. Export package (master, Short, subtitles, metadata JSON) — **no auto-publish yet**.
Exit criteria: one command produces an episode package from a chosen concept; human approves in dashboard; costs and provenance recorded; tests green.

## Phase 4 · Launch preparation (2–3 weeks, overlaps Phase 3)
Channel creation by the owner (external account, owner action), channel art, description, playlists, YouTube API OAuth for private uploads, 7+ approved episodes, 30-day calendar locked, legal review (trademark, privacy), AI disclosure settings.

## Phase 5 · Daily operations
Start at 3 mains/week; weekly analytics report; move to daily only when the cadence criteria are met. Public publishing only under the owner's explicit authorisation.

## Phase 6 · International expansion
Turkish first (strong market evidence in the reference), then Spanish, Portuguese, German, French. Localize proven songs: native lyricist adaptation (not literal translation), native singer or licensed voice, re-sync lip shots, native QA.

## Recommended path to MVP (summary)
Do **not** build the full 13-agent platform first. Prove the creative and the unit cost with 3 pilots made by a thin script-driven pipeline, then harden only the stages that proved costly or error-prone into the MVP. This keeps spend low and avoids automating a process that has not been validated.
