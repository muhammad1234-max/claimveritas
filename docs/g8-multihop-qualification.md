# Multi-hop qualification preparation — owner/adjudicator material

**Offline engineering inspection, 2 December 2026. Not human gold. Do not include
this report in blind reviewer packets or model prompts.** The owner accepted the
methodology at `0d02bae`; this report does not change a case, label, path or metric.
Independent human qualification remains required.

## Source and method

Inspected the frozen original English OJ, 12 July 2024, document
`EU_2024_1689_OJ_2024_07_12_EN`, raw SHA-256
`8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.
All source text and offsets below come from UTF-8 snapshot loading and the existing
G4 matcher, not rendered HTML or a current consolidated edition. Short section
labels below expand to this document ID plus `:`. A complete root contains its
children; two quotations from one root are not automatically two provisions.

For each claim, ask what information is lost if only the origin or target is read.
A directed path may be mechanically correct while unnecessary to answer the
assertion. Retrieval of two roots is not proof of reasoning. The proposed candidate
source slices also are not final gold: in CV-12/13 the named final target alone does
not establish the asserted referencing/check relationship.

Only the existing **12 audited occurrences** are permitted. Their audit metadata
still says independent team legal review is pending; this report does not turn
source inspection into independent human annotation. Relevant occurrence aliases:

| Alias | Existing directed occurrence | Exact allowlisted ID |
|---|---|---|
| R11 | `ART_11_P1` → `ANNEX_IV` | `a38e7bfaa12d24e5807409b681dc80b9b869a2f94f72fe2bac9fab11198dcdc2` |
| R9 | `ANNEX_IV_ITEM_5` → `ART_9` | `021fe349a2cf582848f04d94be41d1b8c41b4b36f568c636c612143875a8373f` |
| R43 | `ART_43_P2` → `ANNEX_VI` | `958feec05b8e9a1d214c5cafa3205e1f489fb92255faa4ae254caabf04528197` |
| R17 | `ANNEX_VI_ITEM_2` → `ART_17` | `24ce4cbe7e1d31d87523cd52ff199d137a1ffc061cae6b7d5b2195afb9bf866d` |
| R6 | `ART_6_P2` → `ANNEX_III` | `e19dbf778dcab621d548ce5f752582494daf0fa33824035101133ac1285c33f3` |

R11→R9 and R43→R17 are connected through **downward containment** inside the
target annex. This consumes two reference hops, not an invented annex-to-item
reference. R6's reverse heading reference is also audited, but a return cycle
does not add an independently required premise. No unreviewed candidate or
unresolved diagnostic is promoted.

## CV-11

**Exact current claim:** “The technical documentation provision directs providers
to minimum documentation elements in Annex IV.”

- Intended origin/target: `ART_11_P1` → `ANNEX_IV` (R11, one hop).
- Origin alone: **yes**. Paragraph 1 explicitly says the documentation shall
  contain, at a minimum, the elements set out in Annex IV. G4-checked original
  slice `ART_11_P1[578:643]` contains that sentence.
- Target alone: its heading identifies documentation referred to in Article 11(1)
  and its opening requires at least the listed information as applicable. It
  substantially states the relationship from the other side; it does not make
  reading both necessary. Exact attribution to the originating sentence is best
  established by Article 11 itself.
- Necessity/path assessment: R11 faithfully represents the pointer, but the claim
  asks only about the pointer, not any target-specific requirement. The path can
  support a lookup task; it does not establish a genuine multi-provision task.
- Preliminary disposition: **likely versioned revision needed** for the multi-hop
  bucket, subject to independent human review.

**Unverified draft D11 (not activated):** “The technical documentation that must be
drawn up before a high-risk AI system is placed on the market or put into service
must include its intended purpose among the minimum documentation elements.”

Potential necessary components: timing/minimum incorporation in `ART_11_P1`, plus
intended-purpose content in `ANNEX_IV_ITEM_1_POINT_A` (R11 then containment).
The origin does not list that content; the target does not supply the pre-market
deadline. Reviewers must check applicability and the SME simplified-form wording
without treating simplification as an invented exemption. The draft may decompose
into more than one atom; it is not guaranteed compatible with a three-call profile.

## CV-12

**Exact current claim:** “The risk management documentation item in Annex IV refers
to the requirements in Article 9.”

- Intended entry path: `ART_11_P1` → `ANNEX_IV`, then containment to
  `ANNEX_IV_ITEM_5` → `ART_9` (R11→R9, two hops).
- Entry origin alone (`ART_11_P1`): **no**, it names Annex IV minimum elements but
  does not state this risk-item/Article-9 relationship.
- Immediate origin alone (`ANNEX_IV_ITEM_5`): **yes**. Its complete substantive
  sentence describes a risk management system in accordance with Article 9;
  G4-checked slice `[118:200]`. The full Annex IV therefore also suffices.
- Final target alone (`ART_9`): **no** for the particular assertion that the annex
  item refers to it; Article 9 supplies risk-system requirements, not that pointer.
- Necessity/path assessment: the two-hop entry is mechanically valid but is an
  optional access route to a single-clause answer. It cannot demonstrate two-hop
  reasoning. **Likely versioned revision needed**, independently reviewed.

**Unverified draft D12 (not activated):** “The detailed risk-management-system
description required in the technical documentation under Article 11 concerns a
process that must run iteratively throughout the high-risk system's lifecycle,
with regular systematic review and updating.”

Potential components: Article 11 documentation incorporation, Annex IV item 5's
description requirement, and `ART_9_P2`'s lifecycle/iteration qualification. Existing
R11→R9 supports the complete entry chain. Annex IV alone does not give lifecycle
content; Article 9 alone does not establish the Annex-IV documentation connection.
Humans must assess whether Article 11 is independently necessary to the final
wording or whether Annex IV→Article 9 is the minimal chain. Do not force two hops
when one reference hop plus two provisions is sufficient. No requirement to spell
out additional details in documentation is inferred beyond the source.

## CV-13

**Exact current claim:** “The internal-control conformity procedure requires
checking the quality management system against Article 17.”

- Intended entry path: `ART_43_P2` → `ANNEX_VI`, then containment to
  `ANNEX_VI_ITEM_2` → `ART_17` (R43→R17, two hops).
- Entry origin alone (`ART_43_P2`): **no**, it routes systems to internal control
  and excludes notified-body involvement, but does not state the QMS/Article-17 check.
- Immediate origin alone (`ANNEX_VI_ITEM_2`): **yes**, it explicitly states that
  check; G4-checked slice `[56:178]`. The complete Annex VI also suffices.
- Final target alone (`ART_17`): **no** for this specific procedural check. It
  describes QMS requirements but does not establish the Annex-VI checking step.
- Necessity/path assessment: the audited chain is usable, but the assertion is
  answered at its intermediate node. **Likely versioned revision needed**, not
  a reason to label a valid traversal as successful reasoning.

**Unverified draft D13 (not activated):** “For high-risk AI systems referred to in
points 2 to 8 of Annex III, the internal-control conformity assessment checks a
quality management system that must include systems and procedures for
record-keeping of all relevant documentation and information.”

Potential components: scope/routing in `ART_43_P2`, QMS checking in
`ANNEX_VI_ITEM_2`, and the specific requirement in `ART_17_P1_POINT_K`. R43→R17
plus containment reaches those components within two hops. No one of these
provisions states the complete scoped assertion. Human review must distinguish
the incorporated QMS requirement from an additional invented assessment procedure.
The point-2-to-8 scope is supplied by Article 43; no unaudited edge to Annex III
is introduced to certify that scope. Compound decomposition/cost must be planned.

## CV-14

**Exact current claim:** “The high-risk classification in Article 6 paragraph 2
points to the systems in Annex III.”

- Intended origin/target: `ART_6_P2` → `ANNEX_III` (R6, one hop).
- Origin alone: **yes**; G4-checked substantive sentence `ART_6_P2[30:170]`
  explicitly incorporates systems referred to in Annex III.
- Target alone: **yes** for the same pointer relationship; the annex heading
  and introductory line explicitly refer to Article 6(2).
- Necessity/path assessment: the path is valid, but either side exposes the
  requested relationship. Specific use categories and Article 6(3) exceptions
  are not tested. **Likely versioned revision needed**, after independent review.

**Unverified draft D14 (not activated):** “An AI system intended to analyse and
filter job applications that performs profiling of natural persons is always
considered high-risk under Article 6, notwithstanding the derogation in Article 6(3).”

Potential components: employment use in `ANNEX_III_ITEM_4_POINT_A` and
`ART_6_P3`'s final profiling clause. R6 reaches the annex use; retain the **complete
Article 6 context**, including paragraphs 2 and 3, as origin evidence. Reading
paragraph 3 is local context, not a fabricated directed edge from a sibling.
Annex III alone lacks the derogation/profiling rule; Article 6 alone lacks the
specific employment use. Profiling is an explicit premise of the draft, not an
inference that all recruitment software profiles people. Definitions/applicability
and the word “always” require human scrutiny; do not generalize beyond this scope.

## CV-15

**Exact current claim:** “Article 43 paragraph 2 directs specified high-risk systems
to the internal-control procedure in Annex VI.”

- Intended origin/target: `ART_43_P2` → `ANNEX_VI` (R43, one hop).
- Origin alone: **yes**, it explicitly supplies the direction, scope and procedure;
  G4-checked complete sentence `[30:273]`.
- Target alone: **no** for the attribution to Article 43(2); it describes internal
  control without identifying that article's routing/scope. This does not overcome
  the fact that the origin alone already answers the claim.
- Necessity/path assessment: valid reference lookup, not proven combined-provision
  reasoning. **Likely versioned revision needed**, subject to human review.

**Unverified draft D15 (not activated):** “For high-risk AI systems referred to in
points 2 to 8 of Annex III, the conformity assessment without a notified body
includes the provider examining the technical documentation to assess compliance
with the relevant essential requirements in Chapter III, Section 2.”

Potential components: scoped route/no-notified-body qualification in `ART_43_P2`
and the examination in `ANNEX_VI_ITEM_3`. R43 plus containment is sufficient;
the target alone does not supply this class/no-body rule, and the origin does not
state the documentation examination. Reviewers must preserve “relevant essential
requirements” and not infer that all conformity procedures exclude notified bodies.
This differs from D13's QMS record-keeping task, but topic overlap must be disclosed.

## Draft revision policy and limitations

Draft proposal identifier: **`MH-draft-2026-12-02-v1`**. D11–D15 are engineering
wording proposals only: **unverified, not gold, not authorized replacements**.
They are not placed in a candidate JSON, annotation form, model prompt or retrieval
probe. No expected verdict is assigned by this report. Feasible audited connectivity
is not a claim that the model will retrieve the necessary evidence or reason correctly.

Prefer deciding revision scope **before** commissioning forty independent judgments.
If the owner approves changes, preserve the current candidate file and historical
annotations exactly; create a separately named candidate version and revision log
containing parent digest, exact old/new strings, IDs, reasons, owner approval and
source pin. Preserve 6/4/5/5 counts. Generate a new blank form set bound to the new
dataset digest; changed cases require fresh independent judgments and adjudication.
Do not automatically rebind old signed forms. Unchanged judgments can only be
carried forward under an explicit human reconfirmation/provenance policy; otherwise
review the entire new version. Freeze a **new dataset/checksum**, never overwrite
an old freeze or reuse its results as though the wording were unchanged.

The current freeze intentionally blocks a multi-hop bucket whose humans find
single-provision sufficiency. Preserve that honest finding; seek owner revision,
not a false necessity declaration. Existing metric definitions, failure denominators,
production prompts/retrieval/G4, twelve-reference trust boundary and source snapshot
remain unchanged. No paid request, benchmark allocation or execution grant is made.
