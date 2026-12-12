# COST_ANALYSIS.md

v0.1 · 11 Dec 2026 · **All totals are estimates, not quotes.** No money has been spent.
**[V]** = list price verified on the date shown. **[A]** = assumption.

## 1. Verified unit prices (11 Dec 2026)

| Item | Price | Source |
|---|---|---|
| Veo 3.1 video only, 720p/1080p | $0.20 per unit [V] | Google Cloud Vertex AI pricing page |
| Veo 3.1 Fast video only, 1080p | $0.10 per unit [V] | same |
| Veo 3.1 Lite video only, 1080p | $0.05 per unit [V] | same |
| Veo 3.1 with audio, 1080p | $0.40 per unit [V] | same |
| Runway Gen-4 Turbo | $0.05 per second [V] | Runway API docs |
| Runway Gen-4.5 | $0.12 per second [V] | same |
| Runway Act-Two (performance/lip animation) | $0.05 per second [V] | same |
| Runway Gen-4 Image (1080p) / Turbo | $0.08 / $0.02 per image [V] | same |
| Gemini 3.1 Flash Image ("Nano Banana 2"), 1K | $0.067 per image [V] | Vertex AI pricing |
| Imagen 4 / Imagen 4 Fast | $0.04 / $0.02 per image [V] | same |
| Lyria 3 Pro full song | $0.08 per unit [V] | same |

**Important caveat:** the Vertex page lists Veo "per count" without defining the unit. Google's Gemini API has historically priced Veo **per second of video**; this analysis assumes per second. Verify on the live billing page before budgeting.
**Not verified:** ElevenLabs subscription prices, Suno subscription prices, lip-sync tool prices, voice-actor and composer rates. These appear below only as labelled assumptions.

## 2. Per-episode model (2:30 main video + 1 Short cut from it)

Assumptions [A]: ~30 shots, 150 s of final footage; generated footage = final × "take ratio" (retries and alternatives); keyframes 3 options per shot; LLM costs (scripts, scoring, metadata) $1–3.

| Stage | Low-cost | Balanced (recommended) | Premium |
|---|---|---|---|
| Video model | Veo 3.1 Lite or Gen-4 Turbo, 2× takes = 300 s × $0.05 = **$15** | Veo 3.1 Fast 1080p, 3× = 450 s × $0.10 = **$45** | Veo 3.1 1080p, 4× = 600 s × $0.20 = **$120** |
| Keyframes / ref images | 90 × $0.02–0.04 = **$2–4** | 90 × $0.067 = **$6** | 150 × $0.067–0.134 = **$10–20** |
| Lip-sync pass | included in video model [A] | Act-Two on ~40 s of singing close-ups = **$2** | dedicated pass on all singing shots, ~$5–15 [A] |
| Music generation | tool subscription (see §4) | subscription + 5–10 variants | human producer finishes track [A] |
| Vocals | licensed synthetic voices [A] | synthetic + human edit | adult voice actors [A] |
| LLM + misc compute | $1–3 [A] | $2–4 [A] | $3–6 [A] |
| **Variable compute per episode** | **≈ $20–30** | **≈ $60–80** | **≈ $140–170** |
| Human time per episode [A] | 2–3 h (review + fixes) | 5–8 h (direction, music review, QA) | 15–30 h (plus composer, animator cleanup, actors) |
| Human cost per episode at an example $40/h [A] | $80–120 | $200–320 | $600–1,200, plus external fees (composer/actor rates not verified) |

**Most expensive stages:** (1) human review and creative direction, (2) video generation retries, (3) music finishing if done by humans. Retries are the biggest controllable compute cost.

## 3. Monthly scenarios (variable compute only, mid-point)

Localized versions assumed at ~35% of an original's compute cost [A] (reuse all animation; re-sing vocals; re-render only lip-sync shots; re-time subtitles).

| Volume | Low-cost | Balanced | Premium |
|---|---|---|---|
| 7 videos / month | ~$175 | ~$490 | ~$1,085 |
| 15 / month | ~$375 | ~$1,050 | ~$2,325 |
| 30 / month | ~$750 | ~$2,100 | ~$4,650 |
| 60 / month (30 EN originals + 30 localized) | ~$1,010 | ~$2,840 | ~$6,280 |

Add fixed monthly costs [A]: music/voice tool subscriptions $100–400, cloud (small VM + Postgres + object storage) $50–200, domain and email ~$5. Add human time from §2. **Human time, not compute, dominates the budget at every tier.**

## 4. Tool subscriptions (to price before Phase 2)
Music and voice tools are mostly sold as monthly plans with commercial-use tiers. Their prices were not verified in this pass. Before Phase 2 the owner should approve one music tool and one voice tool after checking current plan prices and terms (see AI_PROVIDER_COMPARISON.md).

## 5. Quality-preserving optimizations
1. **Keyframe-first:** approve still keyframes (cheap, $0.02–0.07) before animating (expensive). Expect fewer video retries.
2. **Reusable sets and character renders:** environments generated once per location and reused.
3. **Draft at 720p / Lite, final at 1080p** only for approved shots.
4. **Localize hits, not everything:** only songs that perform get 5 language versions.
5. **Shorts from the master,** never separate generations.
6. **Hard caps:** per-episode cap (balanced: $120), daily cap, monthly cap, enforced by the orchestrator; jobs pause and ask a human when a cap is hit.

## 6. Revenue
No revenue projection is given. Made for Kids videos lose personalized ads, comments and notifications [V, YouTube Help 9632097], which lowers revenue per view by an unknown amount. Business options (streaming, books, licensing) are listed in BRAND_STRATEGY.md §9 without forecasts.
