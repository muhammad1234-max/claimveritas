# Actual presentation evidence assets

Captured from the local running application on 2 December 2026. These are historical
snapshots, **not generated illustrations or live inference replay**. No new provider
request occurred. Source edition: original English OJ, 12 July 2024.
Verified viewer implementation: local commit `9cff752`.

| File | Meaning |
|---|---|
| `accepted-art11.json` | Faithful read-only export of the presentation API's original persisted run and derived validated accounting/paths. Same UUID, not a new DB run or fabricated copy. |
| `verified-quote-1.txt`, `verified-quote-2.txt` | Exact UTF-8 original source strings, identical to the preserved live quote files, lengths 1,184 / 396 Unicode code points. No added newline or text cleanup. |
| `historical-openai-overview.jpg` | Actual historical-page notice/header. |
| `historical-verdict.jpg` | Actual SUPPORTED result and explicitly separated model explanation. |
| `historical-verified-quotation.jpg` | Viewport showing the checked original quotation; full text is in the JSON/TXT and full-page image. |
| `historical-openai-full.jpg` | Full-page capture with citation details and audited paths expanded. |
| `offline-mock-review.jpg` | Separate new mock rehearsal review, explicitly marked engineering-only, not human benchmark gold. |

Screenshots preserve what was actually visible at capture time; later metadata
presentation improvements do not turn them into updated/live evidence. Browser
viewport screenshots naturally show part of a long source paragraph; the stored
and displayed application quotation remains complete. Source links need internet;
these backup files do not. Offline viewing cannot rerun PostgreSQL/G4—state the
last verified snapshot status if the database is unavailable.

No screen recording or PPTX deck was created. The outline, speaker notes, Mermaid
source and exact recording checklist are provided separately. The database dump
and original immutable experiment artifacts remain private/ignored outside this
folder; do not publish them or `.env` with presentation material.

The two raw quotation files intentionally retain the official source's leading/
trailing whitespace. Their scoped Git attributes preserve bytes and exclude those
source-whitespace checks; do not run formatting or trim them. Other code/doc checks
remain enabled. `manifest.json` records exact file hashes.
