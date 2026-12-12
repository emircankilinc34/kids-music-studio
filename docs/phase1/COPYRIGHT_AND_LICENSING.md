# COPYRIGHT_AND_LICENSING.md

v0.1 · 11 Dec 2026 · **Not legal advice.** A lawyer in the owner's jurisdiction should review before launch and before any licensing deal.

## 1. Why this matters for this brand
The long-term value (books, toys, licensing) depends on **owning** the characters, songs and name. Two verified facts shape the plan:
- **US Copyright Office (Part 2 report, Jan 2025):** AI outputs are protectable only where a human determined sufficient expressive elements; **prompts alone are not enough**; human-authored material perceptible in the output, or creative human selection/arrangement/modification, can be protected. [V, copyright.gov]
- **Suno's revised terms (Dec 2025):** paid users get commercial-use rights but are "generally not considered the owner" of songs. [V, Music In Africa]
Other countries (EU, Türkiye, UK) have their own rules; not reviewed here.

## 2. Policy: human authorship for core IP
| Asset | Rule |
|---|---|
| Character designs (5 main) | Final model sheets drawn or substantially redrawn by a human artist under a written assignment. AI drafts allowed as reference. |
| Brand name and logo | Human-designed logo; trademark search and filing in key classes (9, 16, 25, 28, 41) before launch. |
| Theme song and character signature songs | Human-written melody and lyrics (AI may assist), human producer. Written assignment. |
| Regular episode songs | Lyrics drafted with AI, **edited line-by-line by a human**; melody chosen and edited by a human; record the human decisions in the provenance log. |
| Backgrounds, B-roll, FX | AI generation acceptable under the provider's commercial terms. |

## 3. Provider terms register
For every tool used, store: tool, plan, terms URL, terms version/date, whether commercial use is allowed, whether streaming distribution is allowed, ownership statement, restrictions. Re-check quarterly. Output is governed by the plan active **at creation time** (e.g. Eleven Music terms state this [V]).

## 4. Originality checks (every song, every episode)
1. **Melody similarity:** compare the chorus melody against a reference set of well-known children's songs and public-domain rhymes (interval-sequence comparison) + human musician listen. Flag ≥ 6 consecutive identical intervals with matching rhythm for review.
2. **Lyrics:** search distinctive lines on the web; flag exact matches of ≥ 7 words.
3. **Audio fingerprint:** run the final mix through a fingerprinting service if available; at minimum, upload privately first and check for YouTube Content ID claims before scheduling.
4. **Visual:** compare characters against major kids' franchises (manual checklist in CHILD_SAFETY_POLICY.md QA).
5. **Prompts:** never prompt with artist names, song titles, franchise names, or "in the style of [real creator]".

## 5. Public-domain material
Traditional rhymes may be used only in *new arrangements* and are labelled as traditional; the brand's main value comes from originals. Check that the specific lyrics/translation used are public domain in each target country (many modern translations are copyrighted).

## 6. Voices and likeness
Adult performers or licensed synthetic voices only, with written consent for character use, localization, and future products. No cloning of real people. No children's voices. Store releases with each asset.

## 7. YouTube specifics
- Disclose AI-generated music when it is the main focus of the video, per YouTube's disclosure rules [V, YouTube Help 14328491].
- Content ID: once the catalogue is proven original and owned, the owner may apply for Content ID or use a distributor that offers it. Never claim material that isn't owned.

## 8. Distribution to streaming
Only tracks made under plans that allow streaming (e.g. Eleven Music Creator plan or higher [V]) and with complete provenance records. AI-disclosure rules of each streaming platform must be followed.

## 9. Asset provenance record (stored per asset)
`asset_id, type, created_at, tool, model/version, plan, prompt_hash, input_refs, human_editor, human_changes_summary, terms_snapshot_url, similarity_check_result, approval_by, approval_at`.
