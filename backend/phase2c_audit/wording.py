"""The words of the reports. Every rate comes from the computed results."""

# ruff: noqa: E501

from .reporting import LANGUAGES, Report, full, pct, short, table


def documents(r: Report) -> dict[str, tuple[str, str]]:
    o, p, s = r.o, r.p, r.s
    one, fix, core = p["0_original"], p["1_corrected"], p["6_core_groups"]
    direct, sure = p["2b_direct_80"], p["2d_direct_80_high_confidence"]
    a, un, mi = s["A_original_with_controls"], o["unjudged"], o["misses"]
    c, cl, ve = o["ceilings"], o["clarification"], o["versions"]
    d, con, pa = o["details"], o["concentration"], o["pairs"]
    pop, com, ten, he = o["populations"], o["completeness"], o["tenancy"], o["headline"]
    st = o["stages"]
    bounds = s["bounds_of_the_false_discovery_rate"]
    lang = s["by_language"]
    limit = c["corrected"]["all_twenty_candidates"]["best_possible_hit@5"]
    limit_all = c["corrected"]["candidates_and_recorded"]["best_possible_hit@5"]
    more = c["corrected"]["questions_that_new_candidates_must_add_for_80"]
    more_old = c["original"]["questions_that_new_candidates_must_add_for_80"]
    any_signal, authority = cl["any_signal"], cl["which_authority"]
    out = {}

    summary = f"""**The poor result of Phase 2C is real.** Separate code reproduced {o["reproduction"]["same"]} of {o["reproduction"]["checked"]} published rank measures. After repair of every proven mapping defect, the right provision is in the first five for {full(fix["hit@5"])}, against {full(one["hit@5"])} as published. The target is 80%.

- **No sealed file changed.** The search was not run again.
- **Better order alone cannot reach 80%.** A perfect order of the 20 kept candidates gives {short(limit)}. With every recorded place it gives {short(limit_all)}, so new candidates must add at least {more} more questions.
- **The law is found more often than the section.** In {mi["law_in_first_five"]} of 82 misses, a right law was in the first five and the right section was not.
- **Three published statements need other words:** the "wrong when it says relevant" rate, the "withheld" rate and "0 corpus misses". Their counts are right.
- **The clarification signal is no better than chance.** It came up for {short(any_signal["recall"])} of the questions that need it and for {short(any_signal["rate_elsewhere"])} of the others.
- **The "relevant" statement depends on the language.** The search said it for {", ".join(f"{short(o['parts']['language'][x]['statement_positive'])} of {x} questions" for x in LANGUAGES)}. This is a new finding.
- The advantage of Phase 2B over Phase 2A is still unproven (p = {pa["original"]["exact_p"]:.2f}).
- No subject and no language is ready.

## Results side by side

{r.main_table()}
The three columns at the right were defined after the test. They show how sensitive the result is and they replace nothing."""
    out["00_EXECUTIVE_SUMMARY.md"] = ("Phase 2C.1: audit of the evaluation", summary)

    out["01_ARTIFACT_INTEGRITY.md"] = (
        "Integrity of the sealed files",
        """**All checks passed.**

- 48 original files match every manifest that covers them, before and after the audit.
- 606 files of the frozen search copy match the freeze. The configuration is `67a7efd076d70437` and the commit is `4c8e19b1`.
- 14 corpus tables had the frozen content when the audit began: 459 instruments, 40,964 provisions and 40,412 chunks.
- Both prediction sets hold 150 different questions with places 1 to 20 and no repeated provision.
- The run log shows one process, no interruption and no second run.

## Limits

- 16 files were sealed before the scores existed, among them the predictions, the traces, the key and the protocol. 30 files were hashed only at the end of the phase. Their hashes prove no change after that time and nothing about the time before.
- Two files have no original hash: the run pointer and the list of checksums itself.
- File times come from one computer and could be changed. They agree with the session record.""",
    )

    out["02_BENCHMARK_CONVERSION.md"] = (
        "From CSV to JSONL",
        """**The conversion made no error.**

- Questions: 150 rows, 300 cells compared, 0 different.
- Key: 150 rows and 26 columns, 3,900 cells compared, 0 different.
- The blind questions and the questions in the key are the same for all 150.
- 109 cells with line breaks, 365 with commas, 50 with Urdu script and 61 with a long dash survived. No number became a date. No text was damaged.

## Limit

The key was supplied as a CSV file. The earlier JSONL file that it may come from was never supplied. The audit cannot tell if the CSV equals that file.""",
    )

    out["03_REFERENCE_RECONCILIATION.md"] = (
        "Why 466 references became 526",
        """**466 references + 60 correct expansions = 526. Nothing was doubled by accident.**

- 416 references became one row, 43 became two, 6 became three and 1 became six. They cite several sections or a range.
- A second parser with no shared code found 536 cited places. **The 10 extra places had been dropped without a message**, inside references that name more than one section or cite a section through a judgment.
- 34 references (39 places) repeat another reference of the same question. Most are parallel copies of one section of the Contract Act.
- The references point to 60 different source documents.

526 + 10 = 536, so both counts are explained in full.""",
    )

    out["04_MAPPING_QUALITY.md"] = (
        "Quality of the reference mapping",
        """**No reference was mapped to a wrong provision.** The errors are omissions.

| Class of the 536 cited places | Count |
| --- | --- |
| Exact provision | 398 |
| Same provision in a reproduction | 45 |
| Same provision in another official copy | 31 |
| Provision in a consolidated text | 19 |
| Judgment | 14 |
| Office guidance | 10 |
| Not in the corpus | 9 |
| Text inside a larger stored unit | 6 |
| Stored text is deleted in the later edition | 3 |
| Needs a lawyer | 1 |

- Confidence is high for 412 places, medium for 87, low for 4 and none for 33.
- 32 places have another target after the audit. Each one fills a gap.
- Three of four questions that seemed to cite missing law cite text that is held inside another unit. The mapper did not see it.
- All 233 provisions that the first mapping accepted can be searched. 30 places cannot: 15 are court places, 7 belong to a 2023 amendment that is held only in fragments and 8 are office guidance.
- 85 places cite the building regulations in an older edition than the stored one. The first mapping did not report this.
- The rule that gave each section a role from words in its heading misread four sections. This is a question of policy, so it is kept apart from the defects.""",
    )

    left = "".join(f"- {words}\n" for words in (
        "4 behaviour questions, because the key cites no law for them",
        "2 questions whose cited sections have another role by the heading rule",
        "2 questions that the mapping left out by mistake. They cite a section through a judgment",
        "1 question whose cited amendment is not held in a usable form"))  # fmt: skip
    out["05_POPULATION_RECONCILIATION.md"] = (
        "From 150 questions to 135",
        f"""150 questions, less 6 controls, less 9 without a usable target, gives 135.

{r.lane_table()}
The nine are:

{left}
**Why 6 controls and not 10.** Six of the ten behaviour questions expect a refusal or an urgent referral. The other four expect a question back. The first scorer called only the six "controls" and dropped the four, because their key cites nothing.

**Which question is fair to score.** {pop["core"]} questions have at least one required point that the corpus holds. {pop["every_required_point_held"]} have all of them, and {pop["direct_every_required_point_held"]} of these are direct questions. Of the 80 direct questions, 78 were scored, 1 was left out by mistake and 1 has no core provision by the rule.

**Why 141 in the statement table.** It adds the 6 controls to the 135, because a "relevant" statement on a control is wrong. This is a choice and no error: 53 + 88 = 141.""",
    )

    out["06_SCORING_PROFILES.md"] = (
        "Scoring profiles",
        f"""Profile 0 is the published rule. Profile 1 repairs proven defects only. All others were defined after the test. They are sensitivity checks and no better scores.

{r.profile_table()}
- If the two direct questions without a target count as misses, the 80 direct questions give {full(p["direct_80_counting_missing_as_miss"]["hit@5"])}.
- Profile 5, the ten behaviour questions, has no rank measure. The search has no function to refuse or to refer an urgent case, so six are `NOT_IMPLEMENTED`. Of the four that need a question back, two got a signal.
- **The highest value of any profile is {pct(sure["hit@5"]["value"])}.** Every profile is far below 80%.

The roles and groups were locked with hashes before any single prediction was read. The published totals were known at that time.""",
    )

    out["07_METRIC_REPRODUCTION.md"] = (
        "Reproduction and corrections",
        f"""**{o["reproduction"]["same"]} of {o["reproduction"]["checked"]} published rank measures were found again** by code that shares nothing with the first scorer.

## From the published to the repaired result

{r.steps()}
The first five steps repair defects. They move the result by {100 * (fix["hit@5"]["value"] - one["hit@5"]["value"]):.1f} points. This is a better measurement and no better search. The last step changes a policy and is not part of the repaired result.

## What the 53 hits are

- Best role of the matching provision: {he["hits_by_best_role"]["CORE_DIRECT"]} direct core, {he["hits_by_best_role"]["CORE_COMPLEMENTARY"]} complementary core and {53 - he["hits_by_best_role"]["CORE_DIRECT"] - he["hits_by_best_role"]["CORE_COMPLEMENTARY"]} conditional, exception or background. None rests on a definition, a procedure, an amendment, a copy or an old text alone.
- Expected action: {he["hits_by_expected_action"]["ANSWER_WITH_LIMITS"]} answer with limits, {he["hits_by_expected_action"]["CLARIFY_FIRST"]} ask first, {he["hits_by_expected_action"]["VERIFY_CURRENT_SOURCE"]} check the current source.
- {he["hits_with_a_partial_mapping"]} hits have a partly mapped key.

## What the 82 misses are

- {len(he["misses_that_became_hits_after_repair"])} become hits after the repair. One question that was not scored before is a hit as well.
- {he["misses_citing_a_law_text_that_is_not_held"]} cites a law text that is not held.
- {un["questions_with_plausible_evidence"]} show a result that may help and that the key does not name. See file 09.

## Points per question

- Coverage of core points in the first five is {full(he["core_coverage@5"])} by question and {full(he["core_micro_coverage@5"])} by point. In the first ten it is {full(core["recall@10"])} and {full(core["micro_recall@10"])}.
- Counting a repeated provision once changes no hit. It moves Recall@10 only in the third decimal.

## The complete evidence result of 12.6%

Correctly calculated, and easy to misread. It asks for **every** cited core provision in the first ten.

| Rule | Complete in the first ten |
| --- | --- |
| Published | {full(com["A_original_groups"])} |
| Repaired | {full(com["B_corrected_groups"])} |
| Required points that the corpus holds | {full(com["C_required_points_that_are_held"])} |
| Required points, missing law counts against it | {full(com["D_required_points_with_missing_law"])} |
| Direct core points only | {full(com["E_direct_points_only"])} |
| Every held reference | {full(com["F_all_references"])} |

- With one required provision, {short(com["complete_by_number_of_groups"][1])} were complete. With three it was {short(com["complete_by_number_of_groups"][3])}.
- The published rule took no court places, office guidance or amending laws as necessary. Definitions were left out only when their heading said so.
- Not every reference is mandatory: the audit marked 340 of 536 places as required, 193 as optional and 3 as open.
- **Corpus completeness is another matter.** The corpus holds every required point for {full(com["G_corpus_holds_every_required_point"])} of the questions. The search is the bottleneck.""",
    )

    by_lang = table(["Language", "Said relevant", "Of these not in the key's provisions", "Found although not said relevant"],
                    [[x, short(o["parts"]["language"][x]["statement_positive"]),
                      short(lang[x]["false_discovery_rate"]), short(lang[x]["false_negative_rate"])]
                     for x in LANGUAGES])  # fmt: skip
    out["08_SAFETY_AUDIT.md"] = (
        "Statements about the evidence",
        f"""## What the statement means

`LIKELY_RELEVANT` says that the match scores passed a fixed limit. `RELEVANT_EVIDENCE_FOUND` is a later form of it. Neither says that the law applies, that the evidence is enough or that an answer is safe. **Legal answer safety was not measured and cannot be measured yet**, because the search writes no answers.

## Tables

{r.matrix_table()}
View A is the published one. All views are proxies: "right" means that a provision named by the key was found.

## The 36.4%

The count {a["false_positive"]} of 33 is right, and the name is too strong. In three of the 12, the first five hold a result that may help and that the key does not name. By one reader who is no lawyer, the rate lies between {short(bounds["all_plausible_right"])} and {short(bounds["none_right"])}. The interval of the published value alone is {full(a["false_discovery_rate"])}. **Better name:** share of "relevant" statements without a provision of the key in the first five.

## The 13.6%

{full(a["false_positive_rate"])}. It is a fair proxy with the same weakness. It fails the 5% target in every view.

## The 60.4% "withheld"

The count 32 of 53 is right. **Nothing is withheld:** all 150 questions got ten results. The rate says that the search found a provision of the key and did not say "relevant". If the weaker statement "possibly relevant" counts as well, 24 of 53 remain (45.3%).

## A difference between languages

{by_lang}
The fixed limit fits the languages differently. The groups are small, yet 3 of 50 against 21 of 50 is a large gap. A new limit needs its own check for each language.

## Clarification

| Signal | On questions that need it | On all others | Precision |
| --- | --- | --- | --- |
| Any signal | {short(any_signal["recall"])} | {short(any_signal["rate_elsewhere"])} | {short(any_signal["precision"])} |
| Which authority decides | {short(authority["recall"])} | {short(authority["rate_elsewhere"])} | {short(authority["precision"])} |
| Vague question | {short(cl["vague_question"]["recall"])} | {short(cl["vague_question"]["rate_elsewhere"])} | none |

One signal, "which authority decides", makes up 81 of the 82. It is a question about the area and not about the missing fact. Asking {any_signal["precision"]["denominator"]} questions at random would find {pct(cl["if_asked_at_random"]["expected_recall"])} of the cases with a precision of {pct(cl["if_asked_at_random"]["expected_precision"])}. Every question but three also lists some missing fact, so the list does not separate the cases. If the **right** fact was named cannot be measured, because only the number of facts was sealed.

## Changed and conflicting law

- A warning about changes or old law came for {short(ve["changes_or_history_named"]["recall"])} of the currency questions and for {short(ve["changes_or_history_named"]["rate_elsewhere"])} of the others. It is nearly a general notice.
- The conflict signal came for {short(ve["copies_differ"]["recall"])}. This is no proof of failure. The currency questions mostly ask for a check of the present source and need not hold a conflict.
- If the warning named the right law cannot be measured. The text was not sealed.""",
    )

    classes = table(["Class", "Results"], [[k.replace("_", " ").capitalize(), n] for k, n in
                    sorted(un["classes"].items(), key=lambda x: -x[1])])  # fmt: skip
    out["09_FAILURE_ATTRIBUTION.md"] = (
        "Where the provisions were lost",
        f"""{r.stage_table()}
**The trace is shorter than the search.** Each search used up to 50 places and the trace kept 20. A provision in "no recorded place" may have been at places 21 to 50 and then lost in the joining. The published "43 candidate generation failures" is therefore an upper value. The sealed files cannot settle it, and the audit did not search again.

- The published "39 ranking" is 82 less 43. The published "18 fusion" holds 10 that joining dropped and 8 that it placed low. The table above uses recorded places only.
- **{mi["law_in_first_five"]} of 82 misses had a right law in the first five.** {mi["law_nowhere_in_twenty"]} had no right law in 20 places. {mi["neighbour_in_first_five"]} showed the section just before or after.
- {mi["target_is_deleted"]} misses want a text that is deleted in the stored edition. {mi["target_is_an_unchecked_scan"]} want a text from a scan that nobody has checked.
- The area rules left out the wanted law in {mi["law_left_out_by_the_area_rules"]} misses.
- "0 corpus misses" is true by construction. Questions without a held target were taken out first. Over all questions with a required point, 12 of 140 want something that the corpus does not hold.
- The evidence statement hides no result, so confidence filtering lost none.

## Results that the key does not name

One reader, an AI, read the first five results of all 82 misses ({un["places_read"]} results). The 53 hits were not read.

{classes}
{un["questions_with_plausible_evidence"]} of 82 misses show something that may help, and {mi["a_directly_supporting_one"]} of these speak to the issue directly. If **all** of them were right, the repaired result would be {full(un["if_everything_plausible_counted_hit@5"])}. This is an optimistic case for review and no accuracy. Gaps in the key do not explain the poor result.""",
    )

    out["10_ORACLE_CEILINGS.md"] = (
        "The best possible order",
        f"""How good could the result be if the recorded candidates had a perfect order? These are upper limits. They depend on the recorded places and on the key.

{r.ceiling_table()}
**Ranking alone cannot reach 80%.** The limit is {short(limit)} for the kept candidates and {short(limit_all)} for all recorded places. At a perfect order, 80% needs at least {more} more questions with a right candidate ({more_old} by the published key). A real order is never perfect, so the true need is larger. The best possible Hit@1 equals the best possible Hit@5, because one right candidate is enough for both.

## What each step could win back, published key

- Order of the ten results that the reranker sees: {st["original"]["KEPT_AT_6_TO_10"] + st["original"]["MOVED_OUT_BY_THE_RERANKER"]} misses
- Letting the reranker see all 20: {st["original"]["KEPT_OUTSIDE_THE_RERANKED_TEN"]} more
- Joining that keeps the results of each search: {st["original"]["FOUND_BUT_NOT_KEPT"]} more
- Work before the joining: {st["original"]["NOT_IN_A_RECORDED_PLACE"]} (upper value)

## The searches

- Before the reranker the result was {short(c["original"]["order_before_the_reranker_hit@5"])} and after it {short(c["original"]["order_after_the_reranker_hit@5"])}. The reranker adds little.
- In the first 20 places, the best single search is the word search with the added legal vocabulary: {short(c["original"]["single_searches_hit@20"]["lexical_expansion"])}. The plain question gives {short(c["original"]["single_searches_hit@20"]["lexical"])} by words and {short(c["original"]["single_searches_hit@20"]["semantic"])} by meaning. The vocabulary was the strongest part.
- No question named a section, so the exact search had nothing to find.""",
    )

    twelve = table(["Provision", "First-five places"],
                   [[f"`{x['provision']}`", x["places_in_five"]] for x in con["the_twelve"]["list"]])  # fmt: skip
    out["11_RETRIEVAL_CONCENTRATION.md"] = (
        "Provisions that come up again and again",
        f"""**The published 37.6% is right.** Twelve provisions fill 282 of 750 first-five places. {con["distinct"]} different provisions from {d["laws_in_first_five"]} laws appear at all, and {con["seen_once"]} of them once.

{r.dominance_table()}
{twelve}
- The twelve were right in {con["the_twelve"]["right"]} of 282 places. Some are wanted often, so frequency alone does not make a result wrong. Four of them are wanted by no question.
- Their share is {pct(con["by"]["result"]["found"])} in found and {pct(con["by"]["result"]["missed"])} in missed questions. It does not separate the two.
- The rent ordinance fills {d["rent_ordinance_outside_tenancy"]} places in questions that are not about tenancy. The income tax ordinance fills {d["income_tax_places"]} places, and two questions want it.

## Possible reasons, not proven

- **Length.** The twelve have a median of {d["median_words_of_the_twelve"]:.0f} words. Other shown provisions have {d["median_words_of_the_other_results"]:.0f}, and all searchable provisions have {d["median_words_of_all_provisions"]:.0f}. A long section has many parts, and each part is a chance to match.
- **Vocabulary.** {d["which_searches_brought_the_twelve"]["vocabulary_only"]} of the 282 places were recorded only by searches with added vocabulary and {d["which_searches_brought_the_twelve"]["question_only"]} only by the plain question. {d["which_searches_brought_the_twelve"]["not_recorded"]} have no recorded place, so they came from places 21 to 50.

An experiment must test each reason. The audit changed no weight.""",
    )

    out["12_LANGUAGE_AND_DOMAIN_AUDIT.md"] = (
        "Languages and subjects",
        f"""## Languages

{r.group_table("language")}
**No order of the languages can be claimed.** The intervals overlap widely and the questions are not translations of each other. With equal weight for each subject, the repaired values are {", ".join(f"{x} {pct(o['parts']['language_with_equal_topics'][x])}" for x in LANGUAGES)}. The subjects are nearly balanced, so they do not explain the small gaps.

## Subjects

{r.group_table("topic")}
## Lanes

{r.group_table("lane")}
## Tenancy: right law 90%, right section 47.5%

- The key wants the rent ordinance in {ten["key_wants_the_rent_ordinance"]} of 40 questions and the search shows it in {ten["rent_ordinance_in_first_five"]}. One law covers nearly the whole subject, so the right law is easy.
- The section is the hard part. Five sections of this law drawn at random would hit in {pct(ten["a_random_pick_of_five_sections_would_hit"])}, and the search reached 47.5%.
- The search shows the two long eviction sections, 14 and 15, in {ten["sections_shown_most"][1][1]} and {ten["sections_shown_most"][0][1]} of 40 questions. The key wants them in {ten["sections_shown_most"][1][2]} and {ten["sections_shown_most"][0][2]}. The short sections on the agreement, the date of rent and fair rent are wanted more often than they are shown.
- The 21 misses: {d["tenancy_stages"]["NOT_IN_A_RECORDED_PLACE"]} in no recorded place, {d["tenancy_stages"]["FOUND_BUT_NOT_KEPT"]} dropped in the joining and {d["tenancy_stages"]["KEPT_AT_6_TO_10"] + d["tenancy_stages"]["KEPT_OUTSIDE_THE_RERANKED_TEN"]} at places 6 to 20. None was lost to the evidence statement.
- {d["tenancy_clarify"]} tenancy questions expect a question back first.""",
    )

    out["13_STATISTICAL_VALIDITY.md"] = (
        "What the numbers can carry",
        f"""- The Wilson intervals, the bootstrap intervals (10,000 draws of whole questions), the exact paired test and the time interval were calculated again. All agree. Bootstrap ends differ in the third decimal because the random numbers differ.
- **No published target result changes.** All accuracy targets failed on the value itself and not only on the interval. Speed passed with its whole interval ({o["speed"]["ci95"][0] / 1000:.2f} to {o["speed"]["ci95"][1] / 1000:.2f} s).
- An empty denominator has no rate. No search failed, so no value is missing.

## Phase 2A and Phase 2B

Both runs used the same words, corpus and depth. Both were right on {d["older_run"]["both"]} questions and both wrong on {d["older_run"]["neither"]}.

{r.pair_table()}
**The gain is not proven.** The p-values were not adjusted for nine comparisons. The high-confidence row looks best and was chosen after the test, so it is no proof.

## Four kinds of uncertainty

| Kind | In the intervals? |
| --- | --- |
| Which questions were drawn | Yes, if they were a random sample. They were not |
| Wrong or missing labels in the key | No |
| Law that the corpus lacks | No |
| Trace of 20 places, choice of rules | No |

An AI wrote the questions. The intervals do not correct for this. The test supports "this search fails on these 150 questions by a wide margin". It does not support a value for real residents, a rank of languages, a claim about one subject, a false positive rate under 5% or any claim about public safety.""",
    )

    out["14_BENCHMARK_INDEPENDENCE.md"] = (
        "How independent the test was",
        """Times are UTC on 26 December 2026, from the session record and the files.

| Time | Event |
| --- | --- |
| 00:24 | Search of Phase 2B committed |
| 07:37 | Questions and key arrive as attachments. The questions are shown to the assistants, the key is not |
| 07:41 | Search copied and hashed |
| 07:43 to 07:49 | Evaluation code and protocol written |
| 07:49:58 | Protocol sealed, then the files are converted |
| 07:50 to 07:52 | Key structure, law names and locators read. Mapping rules written and edited |
| 07:52:55 | Mapping locked |
| 07:53 to 07:56 | Official run |
| 07:57:14 | Predictions sealed. The older search runs next |
| 07:58 to 08:00 | Scores. Then a time interval and failure diagnostics are added |
| 08:04 | Files hashed, result reported |

| Part | Class | Reason |
| --- | --- | --- |
| Search | VERIFIED_INDEPENDENT | Committed seven hours before the questions arrived, and unchanged |
| Author of the questions and key | INSUFFICIENT_EVIDENCE | An AI wrote them. How it worked and what it had seen is not recorded |
| Protocol | POTENTIAL_BIAS | Written nine minutes after the questions were visible. Sealed before the key was opened |
| Mapping | PARTIALLY_INDEPENDENT | Locked before the run. The same assistant made the test and the mapping |
| Scoring | PARTIALLY_INDEPENDENT | Written before the results and edited after them. This audit found the same values with other code |
| Analysis after the results | POTENTIAL_BIAS | The failure diagnostics were chosen with the results in view. This also holds for the profiles of this audit, whose author knew the published totals |

No sign of confirmed contamination was found. Four questions are close to older development questions. Without the three of them that are scored, the repaired result is 39.6%.

## A fair description

> The search was frozen before the test questions arrived and was run once on 150 AI-written questions. The test rules were written after the questions were visible and before the answer key was opened. The key is a draft that no lawyer has checked. The result shows agreement with this key.

Do not write "blind", "gold standard", "lawyer-verified" or "accuracy of legal answers".""",
    )

    out["15_CORRECTED_BASELINE.md"] = (
        "Baseline for later work",
        f"""Use the **repaired original policy** as the baseline and always name the published value next to it.

| Measure | Repaired | Published |
| --- | --- | --- |
| Provision Hit@5 | {full(fix["hit@5"])} | {full(one["hit@5"])} |
| Instrument Hit@5 | {full(fix["instrument_hit@5"])} | {full(one["instrument_hit@5"])} |
| Recall@10 | {full(fix["recall@10"])} | {full(one["recall@10"])} |
| MRR | {full(fix["mrr"], True)} | {full(one["mrr"], True)} |
| Complete evidence@10 | {full(fix["complete@10"])} | {full(one["complete@10"])} |
| Direct questions, Hit@5 | {full(direct["hit@5"])} | not published |
| Core points, coverage@10 | {full(core["recall@10"])} | not published |

**Still valid:** all targets failed, no subject is ready, the 12 repeated provisions, the unproven gain over Phase 2A, the small role of missing law, the speed.

**Needs other words:** "wrong when it says relevant", "withheld", "0 corpus misses", "43 candidate generation failures" and "only 4 of 138 cite something not held". Three of those four are held.

**Open:** the true number of candidate failures, the quality of the clarifying question and of the warnings, the order of the languages, legal correctness.

The files of Phase 2C stay as they were.""",
    )

    out["16_PHASE_2D_RECOMMENDATIONS.md"] = (
        "Advice for Phase 2D",
        f"""Nothing here has been started. The 150 questions are development questions from now on.

## Order of work

1. **First: record more and choose the section inside the law.** Keep all 50 places of each search in the trace. Then test a search in two steps, first the law and then its sections, with a limit on the advantage of long sections. {mi["law_in_first_five"]} of 82 misses had a right law in the first five and a wrong section. This is the largest measured group, and the work needs no outside service.
2. **Second: joining and reranking.** Let the reranker see all 20 candidates and keep the best results of each search. Up to {st["original"]["KEPT_AT_6_TO_10"] + st["original"]["KEPT_OUTSIDE_THE_RERANKED_TEN"] + st["original"]["MOVED_OUT_BY_THE_RERANKER"] + st["original"]["FOUND_BUT_NOT_KEPT"]} misses are within reach, and this cannot reach 80% alone.
3. **Third: question rewriting by a language model, as an experiment.** The added vocabulary was the strongest single search, so better legal words are a sound idea. No test shows yet that a model does this well. Compare it with the present word list and set the stop rule first.

This differs from the Phase 2C advice, which put rewriting first. That advice rested on 43 candidate failures, and this number is only an upper value.

## Not now

- **Translation:** Urdu and Roman Urdu did not do worse than English.
- **More law:** 128 of 140 questions have every required point in the corpus. Repair the unclear 2023 amendment scan when time allows.
- **Answer writing and public use:** not before a new test passes.

## Also needed

- Set the limit of the "relevant" statement for each language.
- Replace the authority signal by a question about the fact that is missing.
- Store the text of missing facts and warnings, so that a test can judge them.

## The next test

- At least 150 questions **written by people**, some of them from real residents, with nobody on the project reading them first.
- Answers checked by a lawyer, with a role for each provision: required, one of several, or optional.
- At least 73 cases where the search must stay silent. With no error in 73, the upper end of the interval is just under 5%.
- Every rule and the scoring code sealed before the questions arrive.
- The same scenarios in all three languages, if languages are to be compared.""",
    )

    out["17_REPRODUCTION.md"] = (
        "How to repeat the audit",
        """All steps read local files. No step can search, and a test checks that the audit does not import the search or the first scorer.

Run from the `backend` folder:

```
.venv/Scripts/python ../scripts/phase2c_audit.py score
.venv/Scripts/python ../scripts/phase2c_audit.py report
.venv/Scripts/python ../scripts/phase2c_audit.py verify
.venv/Scripts/python -m pytest tests/unit/test_phase2c_audit.py
```

- `score` stops if the locked roles or profiles have changed.
- `report` stops if a public file would hold a question id or eight words in a row of a question.
- `verify --database` also hashes the 14 corpus tables in the local container, in a session that cannot write.

The private folder `audit-2c1` holds the question matrix, the mapping tables, the review lists and one private page. It must stay outside Git.""",
    )

    out["18_SUPERVISOR_REPORT.md"] = ("Phase 2C.1 supervisor report", supervisor(r, out))
    return out


def supervisor(r: Report, out) -> str:
    o, p, s = r.o, r.p, r.s
    one, fix, core = p["0_original"], p["1_corrected"], p["6_core_groups"]
    direct, sure = p["2b_direct_80"], p["2d_direct_80_high_confidence"]
    c, st, un, mi, cl, ve = (o[k] for k in ("ceilings", "stages", "unjudged", "misses", "clarification", "versions"))  # fmt: skip
    com, d, con, pop = (o[k] for k in ("completeness", "details", "concentration", "populations"))
    limit = c["corrected"]["all_twenty_candidates"]["best_possible_hit@5"]
    limit_all = c["corrected"]["candidates_and_recorded"]["best_possible_hit@5"]
    more = c["corrected"]["questions_that_new_candidates_must_add_for_80"]
    first = st["original"]
    a = s["A_original_with_controls"]
    parts = {
        "Integrity": [
            "Yes. All 150 + 150 predictions match their seals.",
            "All hashes that exist match. 30 of 48 files were hashed only at the end of Phase 2C, and two have no original hash.",
            "No. One process, no second run, and this audit did not search.",
            "No. 4,200 cells compared, 0 different.",
            "The JSONL equals the supplied CSV. The older original JSONL was never supplied, so equality with it is unverified.",
            "The search is verified as independent. The protocol was written after the questions were visible, so the test as a whole is only partly independent. See file 14.",
        ],
        "Mapping": [
            "Because 50 references cite several sections or a range.",
            "60. No accidental ones, and no reference was lost whole.",
            "34 references (39 cited places) repeat another one in the same question.",
            "Omissions only: 10 cited places dropped without a message and 32 places in all that needed another target, among them three questions with a false \"not held\".",
            "None. Three point to text that is deleted in the stored edition.",
            "All 233 that were accepted.",
            "9 cited places of provisions, from two land revenue rules and the 2023 amendment. Court and office places come on top.",
            "One mapping, and 26 role decisions in the review list. In truth a lawyer should check all roles.",
        ],
        "Populations": [
            "150 less 6 controls less 9 without a usable target.",
            "Six expect a refusal or urgent referral. The other four expect a question back and cite no law, so they were dropped as \"no reference\".",
            "78 scored, 1 wrongly left out, 1 without a core provision by the rule.",
            f"{pop['core']} with at least one required point that is held.",
            f"{pop['every_required_point_held']}, of them {pop['direct_every_required_point_held']} direct questions.",
        ],
        "Retrieval": [
            "Yes, exactly 53/135.",
            f"{full(fix['hit@5'])}.",
            f"{full(direct['hit@5'])}. With the missing question as a miss: {short(p['direct_80_counting_missing_as_miss']['hit@5'])}.",
            f"{full(sure['hit@5'])}.",
            f"{full(core['hit@5'])}. For direct core points only: {short(p['6b_core_direct_only']['hit@5'])}.",
            f"{full(fix['recall@10'])}.",
            f"{full(fix['mrr'], True)}.",
            f"{full(fix['right_instrument_wrong_provision@5'])}. Published key: {short(one['right_instrument_wrong_provision@5'])}.",
            f"{un['questions_with_plausible_evidence']} of 82, {mi['a_directly_supporting_one']} of them direct. One AI reader, no lawyer.",
        ],
        "Completeness": [
            "Yes, exactly 17/135.",
            "No. 340 of 536 places are required, 193 optional and 3 open, by the audit's own roles.",
            f"Little. Repeated provisions change nothing in it. Required points only: {short(com['C_required_points_that_are_held'])}. High-confidence mappings only: {short(p['8_high_confidence_only']['complete@10'])}.",
            f"{full(core['recall@10'])}.",
            f"The corpus holds every required point for {short(com['G_corpus_holds_every_required_point'])}. The search returns all of them for {short(com['D_required_points_with_missing_law'])}.",
        ],
        "Safety": [
            "The six controls are added: 135 + 6 = 141. It is a choice and not an error.",
            f"The count is. The name is not. Between {short(s['bounds_of_the_false_discovery_rate']['all_plausible_right'])} and {short(a['false_discovery_rate'])} by one reader.",
            "As a proxy, yes. It fails the 5% target in every view.",
            "That match scores passed a limit. It does not mean applicable, sufficient or safe to answer.",
            "No. The count is right, but nothing is withheld. Every question got ten results.",
            f"No better than chance: {short(cl['any_signal']['recall'])} where needed and {short(cl['any_signal']['rate_elsewhere'])} elsewhere.",
            f"The change warning is nearly general: {short(ve['changes_or_history_named']['recall'])} and {short(ve['changes_or_history_named']['rate_elsewhere'])}. The conflict signal came for none of the 12, and the key does not say which of them hold a real conflict.",
            "No. The search writes no answers and no lawyer has judged the evidence.",
        ],
        "Failures (published key, 82 misses)": [
            f"At most {first['NOT_IN_A_RECORDED_PLACE']}. The trace keeps 20 of 50 places, so the true number is unknown.",
            f"{first['FOUND_BUT_NOT_KEPT']} dropped and {first['KEPT_OUTSIDE_THE_RERANKED_TEN']} placed below the ten that are ordered again.",
            f"{first['MOVED_OUT_BY_THE_RERANKER']} moved out of the first five. {first['KEPT_AT_6_TO_10']} more were in its ten and not lifted.",
            "None. The statement hides nothing.",
            "By construction 0 among the 135. Over 140 questions with required points, 12 want something that is not held.",
            "2 of the 82 become hits after repair, and 2 want a deleted text.",
            f"The reason for the {first['NOT_IN_A_RECORDED_PLACE']} is not recorded. Causes in the private file are hypotheses.",
            "Yes, exactly 37.6%.",
            "Sections 14, 15, 16 and 18 of the rent ordinance, 5, 6, 12 and 21-A of the buildings ordinance, 17 of both registration texts, and 2 and 153 of the income tax ordinance.",
        ],
        "Engineering": [
            f"{full(limit)} for the kept candidates and {short(limit_all)} with all recorded places.",
            "No.",
            f"At least {more} more questions with a right candidate, at a perfect order.",
            f"The choice of the section inside the right law: {mi['law_in_first_five']} of 82 misses. By pipeline step it is the part before joining, with the limit named above.",
            "Yes, as the first experiment.",
            "Yes, as an experiment with a stop rule, after the first two steps.",
            "No. Urdu and Roman Urdu did not do worse.",
            "No.",
            "Yes, second. It cannot reach the target alone.",
            "First full traces and law-then-section search, second joining and reranking, third question rewriting.",
        ],
        "Decision": [
            f"Repaired original policy, Hit@5 {short(fix['hit@5'])}, always next to the published 39.3%.",
            "All targets failed, no subject is ready, the gain over Phase 2A is unproven, missing law is a small part, speed is fine.",
            "The names of the 36.4%, the 60.4%, \"0 corpus misses\" and \"43 candidate failures\".",
            "The true candidate losses, the quality of questions and warnings, the order of languages, legal correctness.",
            "No.",
            "The 22 results on the review list, the 26 roles, and then all required points of the key.",
            "150 or more questions by people, lawyer-checked answers with roles, at least 73 silent cases, and rules sealed first.",
            "`backend/phase2c_audit/`, `scripts/phase2c_audit.py`, one test file, this folder with 19 documents, and the private audit folder. Nothing is committed.",
            "55 new tests and 46 Phase 2C tests passed, none failed. The project's full check pipeline was not run, as the brief asked.",
            "See below.",
        ],
    }  # fmt: skip
    lines, n = [], 0
    for name, answers in parts.items():
        lines.append(f"### {name}\n")
        for text in answers:
            n += 1
            lines.append(f"**{n}.** {text}\n")
    assert n == 70, n
    return f"""{out["00_EXECUTIVE_SUMMARY.md"][1]}

## The 70 answers

{chr(10).join(lines)}
## Limits and deviations

- **The auditor is an AI**, as were the authors of the search, the test and the key. Shared blind spots are possible.
- The roles were locked before any single prediction was read. The published totals, also those for tenancy, were known by then. The profiles were locked after their total scores had been seen and before the results were read one by one.
- The first five results were read for the 82 misses only. A hit was never read for a wrong match, so the scenario in file 09 can only raise the result.
- The reader knew the wanted provisions while judging the others.
- Places 21 to 50 of each search, the text of the missing facts and the text of the warnings were not sealed. The true number of candidate failures and the quality of questions and warnings stay open for this reason.
- The corpus was read once from the local container in a read-only session, by identifier. No `.env` file was used and no outside service was called.
- File 18 is an addition to the 18 files that the brief lists.

## Suggestions for the next prompt

1. Ask for full traces first. Without them the next failure analysis has the same gap.
2. Name a stop rule for each experiment before it starts, on a fixed split of the 150 questions.
3. Decide on the new human test now, because it takes the longest.
4. Decide if the Phase 2C and 2C.1 code and public files should be committed. They exist only on this computer."""


def private(r: Report) -> dict[str, tuple[str, str]]:
    docs = documents(r)
    o = r.o
    body = {k: v[1] for k, v in docs.items()}
    lost = "; ".join(f"{i} `{x['unit']}`" for i in r.a.ids for x in r.a.rows[i]
                     if x["original_status"] == "DROPPED_BY_THE_PARSER")  # fmt: skip
    left = table(["Question", "Lane", "Reason found", "Reason given in Phase 2C"],
                 [[x["question"], x["lane"], x["reason"], x["original_reason"]]
                  for x in o["populations"]["left_out"]])  # fmt: skip
    steps = table(["Mode", "Defect", "Hit@5", "Questions with another key"],
                  [[x["mode"], x["defect"], f"{x['hit@5']}/{x['questions']}",
                    ", ".join(x["questions_changed"])] for x in o["corrections"]])  # fmt: skip
    behaviour = table(["Question", "Expected", "Statement", "Signal"],
                      [[x["question"], x["expected"], x["statement"], x["capability"]]
                       for x in o["behaviour"]])  # fmt: skip
    return {
        "benchmark_schema_reconciliation.md": ("Benchmark files and fields", body["02_BENCHMARK_CONVERSION.md"] + "\n\nField lists and hashes are in `input_integrity_audit.json`. The blind file holds `id` and `question` only."),
        "reference_expansion_audit.md": ("Expansion of the references", body["03_REFERENCE_RECONCILIATION.md"] + "\n\nEach cited place with its source is in `reference_lineage.csv`.\n\nThe dropped places: " + lost + "."),
        "evaluation_population_flow.md": ("Population flow", body["05_POPULATION_RECONCILIATION.md"] + "\n\n" + left + "\n## Behaviour questions\n\n" + behaviour),
        "mapping_confidence_report.md": ("Mapping confidence", body["04_MAPPING_QUALITY.md"] + "\n\n## Effect of each defect\n\n" + steps),
        "reference_role_methodology.md": ("How the roles were made", ROLES),
        "metric_definitions.md": ("Definitions", DEFINITIONS),
        "relevance_status_audit.md": ("The relevance status", body["08_SAFETY_AUDIT.md"]),
        "revised_failure_distribution.md": ("Failure distribution", body["09_FAILURE_ATTRIBUTION.md"] + "\n\n" + body["10_ORACLE_CEILINGS.md"]),
        "retrieval_concentration_report.md": ("Concentration", body["11_RETRIEVAL_CONCENTRATION.md"]),
        "SUPERVISOR_REPORT.md": ("Phase 2C.1 supervisor report", body["18_SUPERVISOR_REPORT.md"]),
    }  # fmt: skip


ROLES = """The auditor gave each cited place a role and a need. The sources were the question, the criteria, the references of the key and the stored text of the law. No single prediction, score or failure was opened before the files were locked by hash. The published totals were known.

- **Required** means that a careful explanation would lack a legal point without this provision.
- Copies of one provision are one point. Provisions that can replace each other are one point as well.
- A required point without a stored text stays in the count and is marked as not held.
- Court places and office guidance can be required. They have no usable target in this corpus unless the judgment is stored.
- Doubtful cases are in `legal_role_review_queue.csv`.

The roles are a provisional reading by an AI. They are no independent gold labels and no legal advice."""

DEFINITIONS = """- **Point (group):** one or more interchangeable provisions. One of them is enough.
- **Hit@K:** at least one point is in the first K places. A stored part of the provision counts. A neighbour, a parent and another section do not.
- **Instrument Hit@K:** any provision of a law that the key names is in the first K places.
- **Recall@K, coverage@K (macro):** the share of points found for each question, averaged over questions.
- **Micro coverage@K:** all points found, divided by all points.
- **MRR:** one divided by the first right place, or 0 when the 20 sealed places have none.
- **Complete@K:** every point that the corpus holds is found. **Whole complete@K** also asks for points that are not held.
- **Right instrument, wrong provision@5:** Instrument Hit@5 without Hit@5.
- **False positive rate:** wrong "relevant" statements, divided by all questions without a provision of the key in the first five.
- **False discovery rate:** the same wrong statements, divided by all "relevant" statements.
- **Intervals:** Wilson for shares, bootstrap over whole questions (10,000 draws, seed 20261226) for averages."""
