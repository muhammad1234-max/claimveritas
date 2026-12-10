## Interpretation of errors and evidence coverage

There were zero execution failures and zero provider failures. Five verdicts differed
from the frozen references. CV-13 and CV-14 returned NEEDS_REVIEW against SUPPORTED.
CV-16 and CV-20 returned CONTRADICTED against INSUFFICIENT_EVIDENCE. CV-18 returned
NEEDS_REVIEW against INSUFFICIENT_EVIDENCE. The two contradiction disagreements
involve claims about a named benchmark and the required programming language.
The frozen subset supplies general requirements, while the reference methodology
treats the unsupported specific assertions as insufficient evidence. These are
reference disagreements, without independent human legal adjudication.

Multi-hop verdict agreement was 3/5, while strict necessary-evidence coverage was
0/5. The frozen metric requires each necessary group's exact canonical identifier,
the assessed evidence relation, and the required audited path. Several outputs
use parent article or annex identifiers where the reference requires a paragraph
or numbered annex item. CV-12 additionally retrieved Article 9(2) directly rather
than preserving the required Annex IV item 5 path. CV-13 and CV-14 contain contextual
evidence and abstaining verdicts. A recorded path alone does not meet the metric.

Parent quotations may overlap child provisions. This is a granularity limitation
of the fixed metric and output contracts. No hierarchy-based credit or alternative
score was introduced after execution. The published result remains 0/5. The result
does not establish that no linked source text was retrieved or selected.

| Case | Required source groups | Emitted evidence IDs and roles | Required path recorded |
|---|---|---|---|
| CV-11 | ART_11_P1, ANNEX_IV_ITEM_1_POINT_A | ART_11 (supports), ANNEX_IV (supports) | True |
| CV-12 | ANNEX_IV_ITEM_5, ART_9_P2 | ART_11 (supports), ANNEX_IV (supports), ART_9_P2 (supports) | False |
| CV-13 | ART_43_P2, ANNEX_VI_ITEM_2, ART_17_P1_POINT_K | ART_43_P2 (supports), ANNEX_VI (supports), ART_17 (context) | False |
| CV-14 | ART_43_P1, ANNEX_VII_ITEM_5_3 | ART_43_P1 (supports), ANNEX_VII (context) | False |
| CV-15 | ART_43_P2, ANNEX_VI_ITEM_3 | ART_43_P2 (supports), ANNEX_VI (supports) | False |

The Wilson 95% interval for agreement is 53.1–88.8%.
Retrieval hit@5 is 15/15 cases with required source IDs. Conventional micro recall
is 17/22 identifiers and macro recall is 85.6%. Insufficient-evidence cases without
gold source identifiers are excluded from retrieval denominators. Quotation
integrity is 30/30 returned spans. Tool success is 106/106 observed tool checks.
Abstention includes two INSUFFICIENT_EVIDENCE and three NEEDS_REVIEW predictions.

The provider reported 57,258 input and 6,631 output tokens, including 2,504 reasoning
tokens within output. All 64 HTTP responses were 200 and validated. Per-request
receipts contain actual usage and latency without prompts, headers or hidden
reasoning. The normal workflow produced one atomic claim per input in this run.
Where span selection yielded no evidence, deterministic insufficient-evidence
routing omitted an unnecessary hosted assessment, following the existing graph.
The offline maximum-five-atom path remains a separate engineering test.
