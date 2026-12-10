# MVP backlog and ownership

Local issue IDs mirror stable plan goals. The remote is `Sabeeh138/ClaimVeritas`;
these are local backlog entries, not claims that GitHub issues were created.
Working branch: `goal/g1-source-snapshot`. Future branch names include
`goal/g2-indexing`, etc.; review each completed goal before starting its successor.

| Issue | Deliverable / dependency | Accountable owner | State |
|---|---|---|---|
| G0 | Decisions, locks, contracts, offline preview, Compose gate | Abbas + all | Docker gate passed 2026-11-16; provider-account checks still partial |
| G1 | Approved official edition, raw snapshot, parser and checked links; explicitly approved 2026-11-11 | Zaid | Done; see G1 verification |
| G2 | Corpus migrations/import, FastEmbed, lexical/vector index; after G1 | Zaid | Not started |
| G3 | Deterministic RRF, bounded checked traversal; after G2 | Zaid + Abbas | Not started |
| G4 | Source-bound quote validation and adversarial tests; after G3 | Abbas | Not started |
| G5 | Finite LangGraph assessment and one retry; after G4 | Abbas | Not started |
| G6 | Typed input/evidence/review UI + real routes; after approved G0 contract | Sabeeh (UI), Abbas (API) | Not started |
| G7 | Five real UI→DB→review scenarios; after G5 + G6 | All | Not started |
| G8 | Frozen 20-case evaluation, measured metrics, hardening; after G7 | Zaid leads + all | Not started |
| G9 | Reproduction, real demo/video/report; after G8 | All, Abbas coordinates | Not started |

G0 open issues: verify the selected provider's account entitlement/limits/retention
and durable usage accounting; review the schema handoff and independently reproduce setup on a
teammate laptop. Original proposal review and edition/provider selection are done.
The Docker/Compose, PostgreSQL/pgvector, G0 migration and HTTP smoke gate passed on
2026-11-16 with the project volume preserved. G1 readiness corrections are documented
in `docs/readiness-2026-11-16.md`; G2 remains not started, awaiting user approval.
G1 has pinned source bytes/hash and exact subset coverage after explicit approval.
No G2 persistence/indexing, embedding downloads, graph, live client or evaluation
implementation is included in this session. Stop after G1 for user review.
