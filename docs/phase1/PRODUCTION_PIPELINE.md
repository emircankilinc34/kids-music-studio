# PRODUCTION_PIPELINE.md

v0.1 · 11 Dec 2026

RESEARCH → IDEATION → CONCEPT SCORING → SCRIPT → MUSIC → STORYBOARD → ASSET GENERATION → ANIMATION → EDITING → QUALITY REVIEW → **HUMAN APPROVAL** → SCHEDULED PUBLISHING → ANALYTICS

## Stage specs
| # | Stage | Input | Output | Auto checks | Human gate? |
|---|---|---|---|---|---|
| 1 | Research | calendar slot, last 4 weeks metrics, season | brief signals | — | — |
| 2 | Ideation | brand KB, category quota | **5 concepts** (logline, lesson, lane, character) | duplicates vs catalogue (similar title/lesson/lane in last 30 days) | — |
| 3 | Concept scoring | 5 concepts | ranked list (originality, entertainment, age fit, feasibility, discoverability; 1–5 each) + reasons | safety pre-screen | **Creative director picks** (MVP) |
| 4 | Script | chosen concept | beat sheet (beginning/middle/end), lyrics draft v1–v3 | syllable counts, vocabulary level, banned-words list | human lyric edit |
| 5 | Music | lyrics, lane, key/tempo | 3–5 hook options → full song, stems, instrumental | loudness, peak, tempo ≤ 124, melody similarity | **human listen + choose** |
| 6 | Storyboard | song + timestamps | shot list (time, action, camera, characters, sync point) + timestamped lyrics | avg shot length, one-action rule | quick review |
| 7 | Asset generation | shot list, ref sheets | keyframes (3 options/shot), set renders | character-consistency score vs ref sheets | **approve keyframes** |
| 8 | Animation | approved keyframes | shot clips, lip-sync on singing shots | artefact check, consistency, flash check | — |
| 9 | Editing | clips, music | 16:9 master, 9:16 Short, subtitles (SRT/VTT), end card | duration 2–3 min, loudness −14 LUFS, flash/brightness check | — |
| 10 | Quality review | master | 100-pt automated pre-score + hard-block flags | all of CHILD_SAFETY_POLICY.md | — |
| 11 | Human approval | master + report | approve / revise (per asset) / reject | — | **Required** |
| 12 | Publishing | approved package | private upload, metadata, MFK, AI disclosure, playlist, schedule | metadata honesty lint | owner authorised publishing scope |
| 13 | Analytics | YouTube Analytics (aggregate) | weekly report | observed vs assumed labelled | — |

Each stage writes its outputs as versioned assets with provenance, plus cost and duration. Any stage can be re-run alone; downstream assets are invalidated automatically.

## Daily rhythm (when at daily cadence)
- Morning: ideation + scoring for day D+10; music for D+8; animation for D+5.
- Afternoon: editing + QA for D+3; human approval session (~1–2 h) for D+2 batch.
- Buffer rule: never fewer than **7 approved** episodes scheduled; if buffer < 7, reduce cadence, never quality.

## Per-episode deliverables
Creative brief · narrative concept · timestamped lyrics · storyboard · shot list · per-shot prompts · character refs used · camera notes · animation notes · lip-sync notes · transition specs · edit decision list · master 16:9 · Short 9:16 · audio master · instrumental · SRT/VTT (each language) · 3 thumbnails · metadata (title, description, tags, playlist, MFK, AI disclosure, language) · licence/provenance record · cost and time record.

## Metadata template
- Title: `[Song name] | [What kids do/learn] | Bopsy Bay` (≤ 60 chars, honest).
- Description: 2-line story summary, learning goal for parents, lyrics, credits, AI-use note, no links aimed at kids.
- Tags: 5–10 honest topic tags, no competitor names.

## Weekly analytics report (aggregate only)
Impressions, CTR, average view duration, retention curve shape, traffic sources, returning viewers (where available), category and language performance, cost per video, publishing consistency. Each insight labelled **Observed** or **Hypothesis**; recommended changes listed for next week's ideation.
