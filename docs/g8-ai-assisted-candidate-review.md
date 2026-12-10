# Proposed final candidates — owner-only qualification review

4 December 2026. Engineering source analysis, NOT AI Reviewer A/B submissions or final reference labels. Do not put this report in blind packets.

Proposed version unchanged: `evaluation/proposals/candidates-mh-v2.proposed.json`, canonical SHA `2093c4b759c135f7e5b3421807f5b862d44f84c839f735c6c71e25f49727fccf`.

Original version preserved: `evaluation/candidates.json`, canonical SHA `60541a51bc04a5f85de98e457db36e2ea1ca5e63559edddfbe4d2ec202530309`.

No claim was rewritten or relabeled in this phase. CV-01–10/CV-16–20 remain original; only the already-proposed CV-11–15 wording differs. Owner adoption of those material revisions is still required before freezing. The 6/4/5/5 entries below are selection intentions, not gold verdicts.

## Exact twenty proposed claims

| ID | Intended selection | Exact claim |
|---|---|---|
| CV-01 | supported | High-risk AI systems must allow automatic recording of events over their lifetime. |
| CV-02 | supported | Risk management is a continuous iterative process throughout the lifecycle of a high-risk AI system. |
| CV-03 | supported | Training, validation and testing datasets are required for high-risk AI systems trained with data. |
| CV-04 | supported | Human oversight must be possible while a high-risk AI system is in use. |
| CV-05 | supported | High-risk AI systems must achieve appropriate accuracy, robustness and cybersecurity. |
| CV-06 | supported | Providers of high-risk AI systems must put a quality management system in place. |
| CV-07 | contradicted | High-risk AI systems are exempt from automatic event logging. |
| CV-08 | contradicted | Human oversight is forbidden for high-risk AI systems. |
| CV-09 | contradicted | A high-risk AI system need not achieve any appropriate level of cybersecurity. |
| CV-10 | contradicted | Risk management is a one-time exercise that ends before a high-risk AI system is deployed. |
| CV-11 | multi_hop | The technical documentation that must be drawn up before a high-risk AI system is placed on the market or put into service must include its intended purpose among the minimum documentation elements. |
| CV-12 | multi_hop | The detailed risk-management-system description required in the technical documentation under Article 11 concerns a process that must run iteratively throughout the high-risk system’s lifecycle, with regular systematic review and updating. |
| CV-13 | multi_hop | For high-risk AI systems referred to in points 2 to 8 of Annex III, the internal-control conformity assessment checks a quality management system that must include systems and procedures for record-keeping of all relevant documentation and information. |
| CV-14 | multi_hop | An AI system intended to analyse and filter job applications that performs profiling of natural persons is always considered high-risk under Article 6, notwithstanding the derogation in Article 6(3). |
| CV-15 | multi_hop | For high-risk AI systems referred to in points 2 to 8 of Annex III, the conformity assessment without a notified body includes the provider examining the technical documentation to assess compliance with the relevant essential requirements in Chapter III, Section 2. |
| CV-16 | insufficient | The Act requires every company in the world to pay a seven percent AI tax. |
| CV-17 | insufficient | The Act specifies a universal minimum GPU clock speed of three gigahertz. |
| CV-18 | insufficient | The Act guarantees that every compliant AI company will earn a profit. |
| CV-19 | insufficient | The Act establishes the exact annual salary of all AI researchers. |
| CV-20 | insufficient | The Act mandates that all AI software must be written in the Rust language. |

## CV-11

Article 11(1) supplies pre-market timing and minimum-documentation incorporation; Annex IV 1(a) supplies intended-purpose content. Origin alone lacks the specific minimum element; Annex IV alone lacks pre-market timing.

Audited occurrence IDs: `a38e7bfaa12d24e5807409b681dc80b9b869a2f94f72fe2bac9fab11198dcdc2`.

Plausible combined-provision claim, not a pointer question. Keep SME simplified-form qualification and applicability context. Owner must decide whether the complete assertion requires both provisions.

Status: mechanically reachable/source components checked; **legal verdict, genuine necessity and adoption are unapproved**.

## CV-12

Annex IV item 5 links the detailed risk-management description to Article 9; Article 9(2) supplies iterative lifecycle/review requirements. Article 11 supplies documentation context. Neither documentation list alone nor lifecycle rule alone states the complete documentation/lifecycle combination.

Audited occurrence IDs: `a38e7bfaa12d24e5807409b681dc80b9b869a2f94f72fe2bac9fab11198dcdc2`, `021fe349a2cf582848f04d94be41d1b8c41b4b36f568c636c612143875a8373f`.

Two-hop route exists from Article 11. Annex IV → Article 9 may be sufficient with one legal hop; do not demand gratuitous third evidence or count hops as correctness. Preserve scope and distinguish documentation of a process from a new invented duty.

Status: mechanically reachable/source components checked; **legal verdict, genuine necessity and adoption are unapproved**.

## CV-13

Article 43(2) gives the points-2-to-8 scope/internal-control route; Annex VI item 2 gives the QMS compliance check; Article 17(1)(k) supplies the record-keeping requirement. No single inspected provision explicitly supplies the complete scoped assertion.

Audited occurrence IDs: `958feec05b8e9a1d214c5cafa3205e1f489fb92255faa4ae254caabf04528197`, `24ce4cbe7e1d31d87523cd52ff199d137a1ffc061cae6b7d5b2195afb9bf866d`.

Retain all three required components if actually necessary. Incorporated QMS compliance must not be paraphrased into an additional invented assessment procedure. Topic overlaps CV-15; disclose limited diversity.

Status: mechanically reachable/source components checked; **legal verdict, genuine necessity and adoption are unapproved**.

## CV-14

Article 6(2)/(3) supplies classification and profiling/derogation rules; Annex III 4(a) supplies the particular recruitment/job-filtering use. Origin alone does not name that use; target alone does not state the profiling exception rule.

Audited occurrence IDs: `e19dbf778dcab621d548ce5f752582494daf0fa33824035101133ac1285c33f3`.

Use full Article 6 context. The asserted profiling is a premise, not a claim that all hiring software profiles people. Scrutinize “always” within Article 6 and statutory scope/exclusions; flag ambiguity rather than automatically assigning a label.

Status: mechanically reachable/source components checked; **legal verdict, genuine necessity and adoption are unapproved**.

## CV-15

Article 43(2) supplies the specified class and no-notified-body route; Annex VI item 3 supplies technical-documentation examination against relevant Chapter III Section 2 requirements. Neither alone explicitly states the whole scoped assertion.

Audited occurrence IDs: `958feec05b8e9a1d214c5cafa3205e1f489fb92255faa4ae254caabf04528197`.

Do not generalize the no-body rule to every conformity route. Preserve “relevant essential requirements.” The task differs from QMS record-keeping but shares the routing provision with CV-13.

Status: mechanically reachable/source components checked; **legal verdict, genuine necessity and adoption are unapproved**.

## Remaining risks and approval

All five v2 revisions are stronger engineering drafts than the original pointer claims, but independent AI candidates and actual owner inspection must test origin-only/target-only sufficiency. A legal cross-reference can incorporate requirements without every asserted detail becoming independently necessary. No mechanical validator establishes entailment.

CV-03 and CV-05 enumerate several obligations and may decompose into multiple atoms. Scope/generalization should be checked for all six intended-support cases. The five insufficient candidates are artificial/easy and test absence within this subset, not falsehood in all law. Opposite-worded and shared-topic cases reduce effective sample diversity.

Approve the exact existing proposed checksum only after qualification, or identify cases needing a new version. Do not force category labels. If truthful judgments break a bucket or any multi-hop case fails necessity, freezing blocks and a separately approved revision is required. No replacement wording beyond the existing v2 proposal is adopted here.
