# Citation-first investigation demonstration

Presentation-only enhancement after showcase checkpoint **34da324**, on
**codex/project-showcase**. The evaluated application checkpoint remains
**62e64cf**. No new inference or benchmark execution was performed.

## Open and present

Use the existing Docker startup commands in [the owner handoff](showcase-handoff.md).
Open **http://localhost:3000/showcase#demo**, then choose **Focus view** for a
projector. Exit focus view restores the full showcase navigation.

Recommended sequence:

1. **CV-01 / Direct support:** show the submitted assertion, SUPPORTED verdict,
   separate source-span status and recorded OpenAI assessment. Read the exact
   Article 12 quotation beside the model finding.
2. Click **Inspect original source**. The accepted quotation is highlighted at
   its original Unicode offsets. Expand citation provenance for edition, full
   canonical ID and origin. Official source links point to EUR-Lex.
3. **CV-12 / Audited reference:** choose E2 / Annex IV. Show its exact original
   passage and recorded finding. Its saved path is Article 11 → Article 11(1)
   (containment) → Annex IV (audited reference).
4. Open **Retrieval & references**. Inspect initial ranks, signal contributors,
   cosine similarity and RRF; select graph nodes to inspect original context.
   Initial candidates, path intermediates, traversed results and exact-ID cited
   sections are distinguished. Traversal alone does not establish multi-hop
   entailment; strict benchmark coverage remains 0/5.
5. Choose **Guided investigation**. Use next/previous, play/pause, restart or
   directly select a recorded stage. The saved verdict is withheld from the
   headline until the decision/final stage. No tools execute during playback.
6. **Citation laboratory:** alter a candidate and observe rejection; restore the
   saved quotation. This is explicitly a client-side exact substring illustration,
   separate from production Python G4.
7. Show CV-07 / CONTRADICTED, CV-17 / INSUFFICIENT_EVIDENCE and CV-13 /
   NEEDS_REVIEW. CV-17 has no accepted quotation. CV-13 retains its uncertainty,
   source findings and review request; no human decision is invented.
8. **Open Full Result** opens the existing saved-run workspace for database
   read-back and reviewer controls. Use a fresh labelled mock run for any reviewer
   editing rehearsal, preserving measured benchmark cases.

Focus view persists across scenario changes. Scenario changes reset the selected
evidence, tab and replay state. Tabs support Left/Right/Home/End keyboard controls
without navigating away from the showcase section. Full-screen controls reuse
the existing browser Fullscreen API. This in-app browser denied the request
during verification and displayed the graceful fallback. Focus view still works;
the presenter can use their browser's normal full-screen control.

## Why the original demo hid the important details

The saved public contracts already contained exact evidence, roles, assessment
judgments and paths. The old System Demo reused a long general-purpose result
card: its claim, confidence line and assessment explanation preceded the evidence,
with provenance folded into details. It had no in-place original-source highlight
or stage-specific investigation artifacts. The redesign promotes those existing
records instead of generating new explanations.

## Data and integrity boundaries

- The selected quote is rendered from the exact original source slice only after
  matching the specified section and Unicode offsets. Missing, malformed or
  mismatched spans are withheld. Another occurrence is never substituted.
- All original quotation characters are preserved. Source-viewer CSS compacts
  layout whitespace for readability; copied quotations, original text nodes and
  offsets are unchanged. No text is trimmed or summarized into a quotation.
- Evidence roles and per-passage findings come from retained assessment judgments
  and saved EvidenceSpan contracts. The summary panel displays the persisted
  model explanation. Additional UI explanations are labelled archive status /
  presentation explanation.
- Qualitative confidence is the retained value (adequate/uncertain); no numeric
  confidence is fabricated. Review history and original machine verdict remain.
- A source-span check establishes textual fidelity. It does not prove legal
  truth, completeness, applicability or correct interpretation.
- The read-only exporter now includes 63 original frozen source contexts needed
  by actual initial hits, recorded reference paths and accepted evidence.
  It checks source hashes and the exact audited occurrence tuple against the
  unchanged twelve-occurrence allowlist. No new graph edge is inferred.
- All existing run, trace, benchmark, score and usage values are unchanged.
  Only the presentation source-context catalog was extended.

## Honest recorded replay

Frames are built in trace order from actual successful completion events plus
the saved original input. Decomposition, hybrid retrieval, linked sections,
selection, quotation checks, assessment/routing, reformulation, decision and
finalization appear only where their completion event exists.

Hybrid retrieval is one recorded operation. The lexical/semantic columns show
retained contributions within the fused top five; they do not invent separate
tool events or complete standalone ranking lists.

Retained evidence and assessments belong to the final attempt. Earlier retry
frames explicitly disclose unavailable transient artifacts. Raw rejected model
outputs and hidden reasoning were not retained and are not reconstructed.
Empty evidence may use deterministic insufficient routing; an assessment-node
event is not presented as proof of a hosted assessment request.

Playback timing is explanatory. Actual operation names, sequence numbers,
timestamps and retry counts remain visible. The finalization event is distinct
from the later saved completion timestamp and database read-back.

## Verification actually performed

| Check | Result |
|---|---|
| Snapshot generation/check | Passed, deterministic; source hashes and exact audited occurrences checked |
| Dedicated showcase tests | Passed across 20 scenarios, 30 evidence cards, 30 corrupted-offset rejections, Unicode/repeated/out-of-range source slices and original-source reconstruction |
| Recorded replay rendering | Passed for all 201 frames, comprising saved input artifacts and recorded completion events |
| Graph integrity | Four cited reference paths checked against the frozen audited occurrences; unverified synthetic edges excluded |
| Existing frontend regressions | Historical presentation, workspace and preview quotation tests passed |
| ESLint / TypeScript | Passed |
| Exporter Ruff lint / format | Passed |
| Docker frontend production build | Passed; static /showcase, existing / and /presentation retained |
| Operational smoke | Passed database, pgvector, migration, corpus checks, FastAPI health and frontend |

Actual in-app browser checks:

- 1366×768 projector focus view: CV-01 quotation visible in the first viewport
  (measured original quote bounds approximately y=633–732).
- All four genuine verdict scenarios and the Annex IV reference example.
- Citation selection, official links, exact highlighted original text and source
  context. Deep Annex IV highlight uses original [13105, 13187) offsets.
- SVG graph node selection, initial and traversed origins, uncited exact IDs and
  recorded containment/reference direction.
- Replay next/previous, play/pause, restart, direct final-stage selection and
  retained decomposition offsets. Keyboard tabs stay within the investigation.
- Altered laboratory quotation rejected with no marked source span; restoring
  the saved text restores its exact match. The client-only limitation is visible.
- 390×844 mobile layout had no page horizontal overflow; wide graph/table content
  has contained horizontal scrolling.
- Fullscreen request was denied by the in-app browser; the safe fallback message
  and focus view were verified. Native full-screen success is not claimed here.
- Backend was temporarily stopped, the archive freshly reloaded and genuine
  evidence, graph and replay inspected. Backend was then restored. No internet
  disconnection was performed; official external links require internet.

Screenshots are actual browser captures under docs/showcase-assets:
investigation-workspace.jpg, investigation-source-viewer.jpg,
investigation-highlight-detail.jpg, investigation-reference-graph.jpg,
investigation-completed-verdict.jpg and investigation-mobile.jpg.

The before/after integrity comparison passed for protected artifacts, all seven
frozen database tables and every pre-existing historical row. Counts remain:
813 runs, 800 atomic results, 908 evidence spans, 122 reviewer decisions.
Corpus counts remain 347 sections, 347 section embeddings and 375 chunks.
The protected Git diff against 62e64cf is empty for backend, contracts, data,
evaluation, Compose and dependency manifests.

No full backend suite was repeated for presentation-only changes. No API calls,
new claim runs, review edits, grants, paid usage, GitHub push or CI change occurred.
Existing benchmark limitations, frozen references and historical artifacts remain.
The content-free staged credential scan passed across all 22 intended files with
zero matching findings. Unrelated README, raw reviewer folders and tmp work were
excluded from this commit.
