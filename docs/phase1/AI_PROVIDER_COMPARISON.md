# AI_PROVIDER_COMPARISON.md

v0.1 · 11 Dec 2026 · Based on public docs only. **No API was called and no account was created.** Ratings are judgement [A] until the Phase 2 bake-off measures them.

## Selection criteria
API availability · commercial rights for outputs · fitness for kids' content (terms) · quality and character consistency · cost · reliability · automation features (reference images, seeds, aspect ratios).

## Video generation
| Provider | API | Price (verified 11 Dec 2026) | Character consistency features | Notes |
|---|---|---|---|---|
| Google Veo 3.1 / Fast / Lite (Vertex AI or Gemini API) | Yes | $0.20 / $0.10 / $0.05 per unit, video only 1080p (unit assumed per second) | Image-to-video, reference images | Fits a Google Cloud stack; Lite is good for drafts. Check output terms on Vertex. |
| Runway Gen-4 Turbo / Gen-4.5 | Yes | $0.05 / $0.12 per second | Image-to-video, references | Act-Two ($0.05/s) for performance-driven animation of faces (lip-sync candidate). |
| Kling (various resellers) | Via 3rd parties | Not verified | Reference-to-video | Reseller APIs add terms risk; evaluate only if quality wins clearly. |
| Traditional 3D (Blender + rigged characters) | n/a | Human time | **Perfect** consistency | Best long-term for a franchise: rig once, animate forever. Higher upfront cost. |

**Recommendation:** Phase 2 bake-off on Veo 3.1 Fast vs Runway Gen-4 Turbo with the same 6 shots and the same reference sheets; score consistency, motion quality, artefacts, cost per approved second. Plan a **hybrid path**: AI generation for backgrounds and B-roll, and, once the brand proves itself, rigged 3D versions of the 5 characters for maximum consistency.

## Images (reference sheets, keyframes, thumbnails)
| Provider | Price | Notes |
|---|---|---|
| Gemini 3.1 Flash Image (Nano Banana 2) | $0.067 per 1K image [V] | Multi-image reference editing, good for keeping a character consistent across keyframes. |
| Imagen 4 / Fast | $0.04 / $0.02 [V] | Cheap drafts. |
| Runway Gen-4 Image / Turbo | $0.08 / $0.02 [V] | References supported. |
Human art direction is required to finalise model sheets (copyright, see COPYRIGHT_AND_LICENSING.md).

## Music
| Provider | API | Commercial terms (checked) | Notes |
|---|---|---|---|
| ElevenLabs Eleven Music | Yes | Paid plans allow commercial use; **streaming distribution needs Creator plan or higher**; Free/Starter cannot stream; enterprise needed for film/TV/radio; must follow platform AI-disclosure rules; no prompting with artist names or lyrics of others [V, Eleven Music model terms] | Strong fit for an automated pipeline. Plan prices not verified. |
| Google Lyria 3 / 3 Pro | Yes (Vertex) | $0.04 / $0.08 per unit [V]; output-use terms not reviewed yet | Cheap variant generation. |
| Suno | No official public API confirmed | After the Warner Music deal (Nov 2025), Suno said paid users get commercial rights but "generally are not considered the owner"; free-plan songs non-commercial [V, Music In Africa, 26 Dec 2025] | Weaker ownership position; avoid for core IP. |
| Human composer/producer | n/a | Full ownership via work-for-hire/assignment | **Recommended for the theme song and each character's signature song.** |

**Recommendation:** human-written melody + lyrics (Claude can draft, human edits and owns the choices), realised with an AI music tool for arrangement drafts, then human producer polish for hero songs. This gives the strongest copyright position (see COPYRIGHT_AND_LICENSING.md).

## Voice and singing
Options: ElevenLabs voice design (synthetic, non-cloned) and TTS; adult voice actors (one per character + lead singer). Singing synthesis quality must be tested in the bake-off. **Never clone a real person's voice without a written licence; never use children's voices.** Prices not verified.

## Text / orchestration LLM
Claude (Anthropic API) for ideation, lyrics drafts, scoring, scripts, metadata, QA checklists; model IDs and prices to be confirmed when the MVP is built. Keep prompts and outputs logged for provenance.

## Lip-sync
Candidates: Runway Act-Two; dedicated lip-sync models; or rigged 3D (viseme-driven from audio, most reliable). Bake-off required.

## Publishing
YouTube Data API v3: `videos.insert` with `status.privacyStatus=private`, `status.publishAt` for scheduling, `status.selfDeclaredMadeForKids=true`, and the synthetic-media flag where available. Quota and field names must be checked against the current API reference at build time. OAuth by the channel owner only.

## Not decided (needs owner approval)
Which paid tools to subscribe to. Recommended first purchases for Phase 2, in order: (1) one music tool with a streaming-allowed commercial plan, (2) a Google Cloud or Runway API account with a hard spend cap, (3) one voice tool.
