# G1 source snapshot and coverage

G2 persistence retains this frozen inventory unchanged. See
[G2 verification and schema](g2-verification.md) for the database mapping and local
CPU model pin. Database ingestion is separate from rebuilding these source artifacts.
G3 retrieval and the exact audited traversal boundary are documented in
[G3 verification](g3-verification.md); they do not change source coverage or trust flags.

Edition: **original English Official Journal**, Regulation (EU) 2024/1689,
CELEX **32024R1689**, OJ L 2024/1689, **12 July 2024**. This is not the current
consolidated law and must not be presented as such. Publication text:
https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng

The full **1,262,391-byte XHTML** is retained unchanged in
`data/raw/oj-l-202401689-en.xhtml`, with SHA-256:
`8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.
`.gitattributes` disables text/EOL conversion for that file. It is intentionally
tracked so a clean checkout supports offline parsing/tests. Failed requests and
exploration caches stay ignored. `data/source_manifest.json` records acquisition
time, requested/resolved URLs, byte count, source identity, parser version, every
selected section ID, attribution and derived-artifact checksums.

## Acquisition and authority

EUR-Lex HTML/ELI/text requests returned HTTP 202 empty/browser-verification pages.
Those responses were rejected as corpus material. The official Publications Office
CELLAR SPARQL service identified work `dc8116a1-3fe6-11ef-865a-01aa75ed71a1`, English
expression `.0006`, XHTML manifestation `.0006.03`. Its metadata response is retained
in `data/raw/cellar-english-metadata.json`. Both the CELLAR item URI and standard
Publications Office download handler returned identical XHTML bytes. The successful
handler request and timestamp are recorded in the manifest. Some other official
item/alias requests returned 400/404/500; these are not hidden or treated as evidence.

CELLAR describes the official work/expression/manifestation/item relationships:
https://op.europa.eu/en/web/cellar/cellar-data
The original OJ XHTML technical converter comment is dated October 2024; the pinned
representation is not claimed to be the exact HTML bytes served on 12 July 2024.
Edition identity comes from the original work/OJ metadata, English filename and
original inventory of 113 articles/13 annexes; exact bytes are fixed by checksum.
No consolidated version, third-party transcription, PDF/OCR or additional corpus
was substituted. Referenced directives/regulations are not downloaded.

Attribution: European Parliament and Council of the European Union; published by
the Publications Office of the European Union. Source text retains its attribution
and official identifiers; no logos, stylesheets or linked assets are copied. This
is regulatory source text, not a software package to which we assign an MIT license.
The EUR-Lex legal-notice URL is recorded; it returned a browser-verification page
in this session, so no claim is made that its current reuse terms were read.

## Selected coverage

The full raw publication is an acquisition/audit artifact. The **indexable subset**
contains only these **20 roots**, yielding **347 sections**:

| Roots | Purpose |
|---|---|
| Articles 1, 2, 3 | Subject matter, scope and source-defined numbered definitions |
| Article 6 | High-risk classification, conditions and exceptions |
| Articles 8–15 | Compliance requirements, risk/data management, documentation, logging, transparency, oversight, accuracy/security |
| Articles 16–17 | Provider obligations and quality management |
| Article 43 | Conformity assessment and annex procedures |
| Annexes I, III, IV, VI, VII | Product legislation list, high-risk categories, documentation and assessment procedures |

Counts: 15 article roots, 5 annex roots, 69 paragraphs, 223 points, 35 items.
All remaining **98 articles**, **8 annexes**, recitals, footnotes outside selected
roots and third-party legislation are excluded from the derived corpus. An omitted
provision is out of scope even though its bytes occur in the archival XHTML. Do not
infer that the selected subset answers every regulatory question. It offers enough
direct/contradictory and linked provision structures for the later 20-case benchmark;
the benchmark is **not authored or scored in G1**. Coverage may be revised only by
an explicit versioned change before benchmark freeze.

## Text, identifiers and locations

Parser: **oj-xhtml-1.0.0**, Python standard-library ElementTree (no new dependency).
External DTDs are not fetched; entity declarations and oversized sources are rejected.
`raw_text` is the concatenation of XML-decoded text and internal tail nodes in source
order, preserving NBSP, punctuation, Unicode and formatting whitespace. It is not
HTML markup and is not browser-rendered/normalized text. Offsets are Python Unicode
code points, exclusive end. Hash each section's UTF-8 encoding. No search whitespace
normalization or embedding chunking is performed in G1.

Examples: `ART_6`, `ART_6_P2`, `ART_3_POINT_1`, `ART_16_POINT_C`,
`ANNEX_III_ITEM_1`, `ANNEX_VII_ITEM_3_1`. The last denotes the actual source label
3.1., directly under the annex; no artificial parent item 3 is invented. Full IDs
are prefixed by `EU_2024_1689_OJ_2024_07_12_EN:`. Child sections retain parent label,
source order, root offsets, source text hash, real anchor and child-index locator.
An article without numbered paragraphs does not receive a fabricated `P1`.

Some paragraph fragment IDs occur more than once in the full XHTML (including
amending text). Use a **unique ancestor anchor plus a child-index locator** when
necessary. URLs never use invented point fragments. Annex I has independently
numbered lists in Sections A/B, so this parser keeps it whole rather than inventing
ambiguous item IDs. Article 43(1) repeats `(a)`/`(b)` in separate lists: both ambiguous
point labels are omitted, while their original text remains in the paragraph.
The omission is explicit in diagnostics. Root and descendant texts overlap by
design; G2 must choose search/indexing units without double-counting parent text.

## References and review

`data/parsed/references.json`: **124 resolved occurrences**, including explicit
article/paragraph/point targets, article lists/ranges, annex lists and same-article
paragraph mentions. References are extracted once from each selected root and
assigned to its smallest unambiguous containing section. Mention offsets reconstruct
the exact source substring. Resolution checks actual selected IDs, never creates a
target section. Repeated occurrences remain distinct; no DB duplication is involved.

**12 occurrences** are marked verified after Codex source inspection of the source
context, structural label and destination heading. The audit is explicit in
`data/qa/source_review.json`, tied to the raw checksum and exact mention offset.
This is mechanical source-reference review, **not independent human legal review**
and not evidence entailment validation. The other **112** resolved occurrences are
unreviewed candidates (`verified=false`); future traversal must ignore them until
reviewed. Inspected paths include Article 16(f) → Article 43, Article 43(2) → Annex VI
and Annex VI(2) → Article 17. The Article 6(2)/Annex III cycle is preserved as source
data; bounded traversal/visited sets belong to G3, not G1.

`data/parsed/diagnostics.json`: **57 unresolved occurrences** (46 outside subset,
11 explicit external-instrument references), plus the two ambiguous Article 43 point
labels. Malformed ranges, missing subdivisions and ambiguous relative context also
produce typed diagnostics when encountered; regression tests exercise these cases.
Extraction is intentionally conservative, not a complete legal citation grammar:
implied references, chapters/sections, relative point-only phrases, complex mixed
citations and every external-instrument context are not fully resolved. Unreviewed
candidates can still require correction; only reviewed edges may be traversed.

Readiness correction on 2026-11-16: the original 54 diagnostics were reviewed in
source context. Three GDPR definitions were misclassified as missing AI Act Article 4
because an intervening `point (n)` hid the external-instrument qualifier. The same
grammar defect affected three unreviewed candidates in definitions 27, 28 and 62,
which incorrectly resolved to included Article 2. They are now external diagnostics.
Thus 127 candidates/54 diagnostics became 124 candidates/57 diagnostics; all 12
inspected edges and all 347 section IDs/text hashes are unchanged. Reference
extractor `explicit_text_v1.0.1` is pinned in the manifest, with refreshed derived
artifact hashes. Diagnostic records cannot be passed to the review helper: it
rejects them before mutation. Regression tests include a same-numbered local target
to prove an external instrument is not silently resolved into this corpus.

The 12 inspected occurrences cover seven article-to-annex, three annex-to-article,
and two cross-article references. They are a useful structural sample, not a complete
review of all 112 remaining candidates. They do not yet cover every same-article
paragraph/exception edge or legal interpretation; independent team review remains
needed before treating these as human-approved legal evidence.

Referenced targets can be whole articles/annexes while their outgoing references
are attached to descendant paragraphs/items. G2 preserves parent/root metadata;
G3 accounts explicitly for downward containment when following references.
Containment is not an invented legal-reference edge. The filesystem artifacts alone
do not implement executable traversal; the G3 service does. This matters for paths such as
Article 43(2) → Annex VI → Article 17, and Article 11(1) → Annex IV → Article 9.
These are structurally suitable candidates for later multi-hop evaluation, not
measured retrieval results or pre-labelled benchmark cases.

Coverage remains suitable for a bounded, high-risk-system benchmark with six
supported, four contradicted, five multi-hop and five insufficient case-selection
buckets. Gold verdicts/evidence still require independent annotation and a freeze
in G8. Do not choose claims requiring omitted provisions as if coverage were
complete: important unresolved targets include Articles 40/41 (standards/common
specifications), 47–49 (conformity/marking/registration), 72–74 (monitoring/incidents/
surveillance) and external data-protection instruments. The raw full-act archive
must not be silently indexed in place of the selected subset. No expansion is
necessary for the present prototype.

## Commands and reproducibility

From the repository root, after the existing locked backend install:

```powershell
.\backend\.venv\Scripts\python.exe scripts/ingest.py
.\backend\.venv\Scripts\python.exe scripts/ingest.py --check
.\backend\.venv\Scripts\python.exe -m pytest backend/tests/unit/test_ingestion.py
```

Default build and `--check` require no network, DB, key or weights. Build replaces
only changed derived files, using temporary files; repeated builds preserve bytes
and modification times. `--check` validates the committed source, inventory and all
derived hashes without writing. If the raw file is missing, restore it from Git or
explicitly use `--fetch-missing`; this fetches the fixed official URL with a size cap
and timeout and validates identity/hash **before** caching. Changed upstream bytes
fail closed: create a separately reviewed source version instead of updating hashes
automatically. Test downloads are mocked; normal tests block external network access.

The 12 curated section samples span articles/definitions/annexes. Tests independently
compare all sections against actual source anchors/locators and root substrings,
check hashes/order/hierarchy, inspect reviewed edges, and cover a compact **synthetic**
Unicode/nested-table fixture. The fixture is not legal evidence or evaluation gold.
