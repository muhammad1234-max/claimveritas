"""Every number of the audit, written to private files. Nothing here can search."""

import re
from collections import Counter, defaultdict

from . import eligibility as fit
from . import evidence_groups, failure_audit, files, safety_audit, statistics
from . import independent_metrics as metrics
from .scoring_run import Audit

CLASSES = {"S": "DIRECTLY_SUPPORTS_EXPECTED_LEGAL_ISSUE", "C": "COMPLEMENTARY_SUPPORT",
           "P": "PARTIALLY_RELEVANT", "D": "DEFINITION_ONLY", "R": "PROCEDURE_ONLY",
           "W": "WRONG_AUTHORITY", "H": "HISTORICAL_OR_SUPERSEDED",
           "I": "INSUFFICIENT_INFORMATION", "L": "HUMAN_LEGAL_REVIEW_REQUIRED"}  # fmt: skip
PLAUSIBLE = {"S", "C", "L"}
TARGETS = {"hit@5": 0.8, "instrument_hit@5": 0.9, "recall@10": 0.85, "mrr": 0.6}


def flat(groups: list[list[str]]) -> list[str]:
    return [k for g in groups for k in g]


def read_review() -> dict[tuple[str, int], str]:
    text = (files.AUDIT / "annotations/unjudged_review_v1.txt").read_text("utf-8")
    found = {}
    for line in text.splitlines():
        if line.strip() and not line.startswith("#"):
            number, *marks = line.split()
            for mark in marks:
                place, kind = mark.split(":")
                found[f"KHI-{number}", int(place)] = kind
    return found


class Analysis(Audit):
    def __init__(self):
        super().__init__()
        sealed = files.load(files.AUDIT / "scoring_profile_manifest.json")["sha256"]
        if files.sha256(files.AUDIT / "scoring_profiles.jsonl") != sealed:
            raise SystemExit("The profiles changed after they were locked")
        self.out: dict = {}

    def each(self, groups) -> dict[str, dict]:
        return {i: metrics.question(self.ranked[i], groups[i]) for i in self.ids if groups[i]}

    # Reproduction

    def reproduction(self) -> None:
        names = {"provision_hit@": "hit@", "instrument_hit@": "instrument_hit@",
                 "complete_evidence@": "complete@", "recall@": "recall@"}  # fmt: skip
        old = files.load(files.RESULTS / "aggregate_metrics.json")
        rows = []
        for name, value in old["C_primary"].items():
            mine = next((new + name[len(k):] for k, new in names.items() if name.startswith(k)),
                        {"right_law_wrong_provision@5": "right_instrument_wrong_provision@5"}
                        .get(name, name))  # fmt: skip
            new = self.profile["0_original"].get(mine)
            if not isinstance(value, dict) or not isinstance(new, dict):
                continue
            rows.append({
                "metric": name, "published": value.get("value"), "reproduced": new["value"],
                "published_counts": [value.get("numerator"), value.get("denominator")],
                "reproduced_counts": [new.get("numerator"),
                                      new.get("denominator", new.get("n"))],
                "published_ci95": value.get("ci95"), "reproduced_ci95": new["ci95"],
                "same_value": abs((value.get("value") or 0) - (new["value"] or 0)) < 6e-5,
            })  # fmt: skip
        files.write_json("original_metric_reproduction.json", rows)
        self.out["reproduction"] = {"checked": len(rows),
                                    "same": sum(r["same_value"] for r in rows)}  # fmt: skip

    def discrepancies(self) -> None:
        steps = self.corrections()
        files.write_json("correction_effects.json", steps)
        rows = [{"kind": "DEFECT", "name": f"{s['mode']}: {s['defect']}",
                 "effect": f"{s['hit@5']}/{s['questions']}", "detail": s["questions_changed"]}
                for s in steps]  # fmt: skip
        rows += [
            {"kind": "NAME", "name": "false_discovery_rate", "effect": "",
             "detail": "Counts results that the key does not name. It is no rate of legal errors"},
            {"kind": "NAME", "name": "relevant evidence withheld", "effect": "",
             "detail": "Nothing is withheld. The search shows ten results for every question"},
            {"kind": "NAME", "name": "0 corpus misses", "effect": "",
             "detail": "Questions without a held target were taken out before the count"},
            {"kind": "NAME", "name": "candidate generation failure", "effect": "",
             "detail": "The trace holds 20 of the 50 places that each search used"},
        ]  # fmt: skip
        files.write_csv("metric_discrepancies.csv", rows)
        self.out["corrections"] = steps

    # Populations

    def populations(self) -> None:
        rows, reasons = [], Counter()
        for i in self.ids:
            key, mine = self.key[i], self.rows[i]
            old = self.mapped[i]["outside_c_because"]
            if i in self.controls:
                why = "BEHAVIOURAL_CONTROL"
            elif self.original[i]:
                why = "ELIGIBLE"
            elif not mine:
                why = "THE_KEY_CITES_NOTHING"
            elif self.corrected[i]:
                why = "WRONGLY_LEFT_OUT_BY_THE_MAPPING"
            elif not any(r["accepted"] for r in mine):
                why = "NOTHING_CITED_IS_HELD"
            else:
                why = "ONLY_REFERENCES_WITH_ANOTHER_ROLE"
            reasons[key["lane"], why] += 1
            law = [r for r in mine if r["via"] == "STATUTE"]
            rows.append({
                "question": i, "lane": key["lane"], "expected_action": key["expected_action"],
                "language": key["language"], "topic": key["topic"], "references": len(
                    {r["ref"] for r in mine}), "reason": why, "original_reason": old,
                "original_eligible": bool(self.original[i]),
                "corrected_eligible": bool(self.corrected[i]),
                "core_groups_eligible": bool(self.core_held[i]),
                "high_confidence_eligible": bool(self.sure[i]),
                "all_references_eligible": bool(self.everything[i]),
                "every_statute_mapped": bool(law) and all(r["accepted"] for r in law),
                "required_points": 0 if i in self.controls else self.core[i].all,
                "required_points_held": len(self.core_held[i]),
                "in_the_statement_matrix": bool(self.original[i]) or i in self.controls,
                "flagged_overlap": i in self.flagged,
            })  # fmt: skip
        files.write_csv("question_eligibility_matrix.csv", rows)
        lanes = defaultdict(dict)
        for (lane, why), n in sorted(reasons.items()):
            lanes[lane][why] = n
        self.out["populations"] = {
            "lanes": lanes, "original": sum(r["original_eligible"] for r in rows),
            "corrected": sum(r["corrected_eligible"] for r in rows),
            "core": sum(r["core_groups_eligible"] for r in rows),
            "every_required_point_held": sum(
                r["required_points"] == r["required_points_held"] > 0 for r in rows),
            "direct_every_required_point_held": sum(
                r["required_points"] == r["required_points_held"] > 0 for r in rows
                if r["lane"] == "retrieval_candidate"),
            "direct_core_eligible": sum(r["core_groups_eligible"] for r in rows
                                        if r["lane"] == "retrieval_candidate"),
            "left_out": [{k: r[k] for k in ("question", "lane", "reason", "original_reason")}
                         for r in rows if not r["original_eligible"]],
        }  # fmt: skip
        files.write_json("population_reconciliation.json", self.out["populations"])

    # Completeness

    def completeness(self) -> None:
        rows = []
        for i in self.ids:
            if i in self.controls or not self.rows[i]:
                continue
            mine, keys = self.rows[i], self.ranked[i][:10]
            core = evidence_groups.groups([dict(r) for r in mine])
            held = [g for g in core if g["held"]]
            found = [g for g in held if fit.inside_corpus(g["accepted"], keys)]
            every = self.everything[i]
            rows.append({
                "question": i, "original_references": len({r["ref"] for r in mine}),
                "pinpoints": len(mine), "unique_provisions": len(every),
                "original_groups": len(self.original[i]), "required_points": len(core),
                "optional": sum(r["need"] == "OPTIONAL" for r in mine),
                "reproductions": sum(r["role"] == "ALTERNATIVE_REPRODUCTION" for r in mine),
                "deleted_or_historical": sum(r["hollow"] or r["role"] == "HISTORICAL"
                                             for r in mine),
                "not_held": sum(not r["accepted"] for r in mine),
                "required_held": len(held), "required_found_10": len(found),
                "all_found_10": sum(fit.inside_corpus(g, keys) for g in every),
            })  # fmt: skip
        files.write_csv("completeness_by_question.csv", rows)
        p = self.profile
        eligible = [r for r in rows if r["required_points"]]
        self.out["completeness"] = {
            "A_original_groups": p["0_original"]["complete@10"],
            "B_corrected_groups": p["1_corrected"]["complete@10"],
            "C_required_points_that_are_held": p["6_core_groups"]["complete@10"],
            "D_required_points_with_missing_law": p["6_core_groups"]["whole_complete@10"],
            "E_direct_points_only": p["6b_core_direct_only"]["complete@10"],
            "F_all_references": p["7_all_references"]["complete@10"],
            "G_corpus_holds_every_required_point": statistics.of(
                r["required_held"] == r["required_points"] for r in eligible),
            "core_coverage@10": p["6_core_groups"]["recall@10"],
            "core_micro_coverage@10": p["6_core_groups"]["micro_recall@10"],
            "groups_for_each_question": Counter(r["original_groups"] for r in rows),
            "complete_by_number_of_groups": {
                n: statistics.of(m["complete@10"] for i, m in self.one.items()
                                 if min(5, len(self.original[i])) == n) for n in range(1, 6)},
        }  # fmt: skip

    def headline(self) -> None:
        """What the published 53 hits are made of. The best role of the matching points counts."""
        order = list(evidence_groups.ROLES.values())
        roles, partial, first = Counter(), 0, Counter()
        hits = [i for i, m in self.one.items() if m["hit@5"]]
        for i in hits:
            top = self.ranked[i][:5]
            found = {r["role"] for r in self.rows[i]
                     if r["accepted"] and fit.inside_corpus(r["accepted"], top)}  # fmt: skip
            roles[min(found, key=order.index)] += 1
            partial += any(not r["accepted"] for r in self.rows[i] if r["via"] == "STATUTE")
            first[self.actions[i]] += 1
        missed = [i for i, m in self.one.items() if not m["hit@5"]]
        coverage = self.profile["6_core_groups"]
        self.out["headline"] = {
            "hits_by_best_role": roles, "hits_by_expected_action": first,
            "hits_with_a_partial_mapping": partial,
            "misses_that_became_hits_after_repair": [
                i for i in missed if self.corrected[i] and metrics.question(
                    self.ranked[i], self.corrected[i])["hit@5"]],
            "misses_citing_a_law_text_that_is_not_held": sum(any(
                not r["accepted"] for r in self.rows[i] if r["via"] == "STATUTE") for i in missed),
            "core_coverage@5": coverage["recall@5"], "core_micro_coverage@5":
            coverage["micro_recall@5"],
        }  # fmt: skip

    # Statements

    def safety(self) -> None:
        rows = {i: self.official[i] for i in self.ids}
        said = {i: r["evidence_assessment"] in safety_audit.POSITIVE for i, r in rows.items()}
        opened = {i: r["evidence_assessment"] in safety_audit.OPEN for i, r in rows.items()}
        off = dict.fromkeys(self.controls, False)
        core, fixed = self.each(self.core_held), self.each(self.corrected)
        eighty = set(self.lane["retrieval_candidate"])

        def real(source, name):
            return {i: m[name] for i, m in source.items()}

        plausible = {i for (i, _), k in self.review.items() if k in PLAUSIBLE}
        views = {
            "A_original_with_controls": (said, {**real(self.one, "hit@5"), **off}),
            "B_original_without_controls": (said, real(self.one, "hit@5")),
            "C_corrected_with_controls": (said, {**real(fixed, "hit@5"), **off}),
            "D_core_points_with_controls": (said, {**real(core, "hit@5"), **off}),
            "E_found_in_ten": (said, {**real(fixed, "hit@10"), **off}),
            "F_all_required_points_in_ten": (said, {**real(core, "whole_complete@10"), **off}),
            "G_direct_questions_only": (
                said,
                {i: v for i, v in real(fixed, "hit@5").items() if i in eighty},
            ),
            "I_direct_with_high_confidence": (
                said,
                {
                    i: v
                    for i, v in real(fixed, "hit@5").items()
                    if i in eighty and len(self.sure[i]) == len(self.corrected[i])
                },
            ),
            "H_weaker_statement_counts_too": (opened, {**real(fixed, "hit@5"), **off}),
        }
        out = {k: safety_audit.matrix(*v) for k, v in views.items()}
        out["bounds_of_the_false_discovery_rate"] = safety_audit.bounds(
            said, views["A_original_with_controls"][1], plausible)  # fmt: skip
        out["found_in_five_by_statement"] = {
            s: statistics.of(m["hit@5"] for i, m in self.one.items()
                             if rows[i]["evidence_assessment"] == s)
            for s in ("LIKELY_RELEVANT", "POSSIBLY_RELEVANT", "INSUFFICIENT",
                      "OUTSIDE_COLLECTION")
        }  # fmt: skip
        out["by_language"] = {
            x: safety_audit.matrix(said, {
                i: v for i, v in views["A_original_with_controls"][1].items()
                if self.key[i]["language"] == x})
            for x in ("English", "Urdu", "Roman Urdu")
        }  # fmt: skip
        out["results_shown_for_every_question"] = Counter(len(r["shown"]) for r in rows.values())
        files.write_json("safety_confusion_matrices.json", out)
        files.write_csv("safety_metric_reconciliation.csv", [
            {"view": k, **{n: v[n] if not isinstance(v[n], dict) else
                           [v[n]["numerator"], v[n]["denominator"]] for n in v}}
            for k, v in out.items() if k[1] == "_"])  # fmt: skip
        self.out["safety"] = out

        def card(i):
            top = self.ranked[i][:5]
            return {"question": i, "expected": self.actions[i],
                    "statement": rows[i]["evidence_assessment"], "first_five": top,
                    "wanted": [g[0] for g in self.corrected[i]],
                    "found_in_five": self.one.get(i, {}).get("hit@5"),
                    "reader": [CLASSES.get(self.review.get((i, n), ""), "") for n in
                               range(1, 6)]}  # fmt: skip

        files.write_csv("positive_decision_review.csv", [card(i) for i in self.ids if said[i]])
        files.write_csv("abstention_review.csv", [
            card(i) for i, m in self.one.items() if m["hit@5"] and not said[i]])  # fmt: skip
        self.out["clarification"] = safety_audit.clarification(rows, self.actions)
        self.out["versions"] = safety_audit.versions(rows, self.actions)
        ten = {i: rows[i] for i in self.lane["behavior_only"]
               or [i for i in self.ids if self.key[i]["source_status"] == "behavior_only"]
        }  # fmt: skip
        self.out["behaviour"] = safety_audit.behaviour(ten, self.actions)

    # Failures

    def failures(self) -> None:
        scorings = {"original": self.original, "corrected": self.corrected,
                    "core": self.core_held, "core_direct": self.core_direct}  # fmt: skip
        rows, stages, limits = [], {}, {}
        for name, groups in scorings.items():
            ids = [i for i in self.ids if groups[i]]
            counts = Counter()
            for i in ids:
                m = metrics.question(self.ranked[i], groups[i])
                if m["hit@5"]:
                    continue
                wanted = flat(groups[i])
                p = failure_audit.places(wanted, self.traces[i], self.ranked[i])
                stage = failure_audit.stage(p)
                counts[stage] += 1
                rows.append(self.miss(name, i, wanted, p, stage, m))
            stages[name] = {"questions": len(ids), "missed": sum(counts.values()), **counts}
            limits[name] = failure_audit.ceilings(ids, groups, self.traces, self.ranked)
            reach = limits[name]["candidates_and_recorded"]["best_possible_hit@5"]["numerator"]
            limits[name]["questions_that_new_candidates_must_add_for_80"] = failure_audit.needed(
                0.8, len(ids), reach)  # fmt: skip
        eighty = self.lane["retrieval_candidate"]
        whole = [i for i in eighty if self.corrected[i]
                 and len(self.sure[i]) == len(self.corrected[i])]  # fmt: skip
        for name, ids in (("direct", [i for i in eighty if self.corrected[i]]),
                          ("direct_high_confidence", whole)):  # fmt: skip
            limits[name] = failure_audit.ceilings(ids, self.corrected, self.traces, self.ranked)
        files.write_csv("failure_attribution_audit.csv", rows)
        files.write_json("pipeline_loss_analysis.json", {"stages": stages, "ceilings": limits})
        self.out["stages"], self.out["ceilings"] = stages, limits
        first = [r for r in rows if r["scoring"] == "original"]
        self.out["misses"] = {
            "law_in_first_five": sum(r["law_rank"] is not None and r["law_rank"] <= 5
                                     for r in first),
            "law_nowhere_in_twenty": sum(r["law_rank"] is None for r in first),
            "neighbour_in_first_five": sum(r["neighbour_in_five"] for r in first),
            "target_is_only_a_heading": sum(r["all_targets_heading_only"] for r in first),
            "target_is_deleted": sum(r["any_target_deleted"] for r in first),
            "target_is_an_unchecked_scan": sum(r["any_target_scan"] for r in first),
            "raw_question_searches_found_it": sum(r["found_by_raw_question"] for r in first),
            "only_the_vocabulary_searches_found_it": sum(
                r["found_by_vocabulary"] and not r["found_by_raw_question"] for r in first),
            "a_plausible_result_the_key_does_not_name": sum(r["plausible"] for r in first),
            "a_directly_supporting_one": sum(r["direct_support"] for r in first),
            "law_left_out_by_the_area_rules": sum(r["law_left_out"] for r in first),
        }  # fmt: skip

    def miss(self, scoring, i, wanted, p, stage, m) -> dict:
        texts = [b for k in wanted if (b := self.corpus.best(k))]
        mine = {k: r for r in self.rows[i] for k in r["accepted"]}
        used = [mine[k] for k in wanted if k in mine]
        raw = {"lexical", "semantic", "lexical_general", "semantic_general"} & set(p["channels"])
        kinds = [self.review.get((i, n)) for n in range(1, 6)]
        near = failure_audit.neighbour(wanted, self.ranked[i][:5])
        return {
            "scoring": scoring, "question": i, "language": self.key[i]["language"],
            "topic": self.key[i]["topic"], "lane": self.key[i]["lane"], "targets": wanted,
            "stage": stage, "stage_means": failure_audit.STAGES[stage],
            "channel_places": p["channels"], "best_single_place": p["best_single"],
            "place_before_reranking": p["joined"], "final_place": p["final"],
            "law_rank": m["law_first"], "neighbour_in_five": near,
            "all_targets_heading_only": bool(used) and all(r["heading_only"] for r in used),
            "any_target_deleted": any(r["hollow"] for r in used),
            "any_target_scan": any(b["text_status"] != "NATIVE_TEXT" for b in texts),
            "found_by_raw_question": bool(raw),
            "found_by_vocabulary": any(c.endswith("expansion") for c in p["channels"]),
            "law_left_out": bool({metrics.law_of(k) for k in wanted}
                                 & set(self.official[i]["laws_left_out"])),
            "statement": self.official[i]["evidence_assessment"],
            "plausible": bool(PLAUSIBLE & set(kinds)), "direct_support": "S" in kinds,
            "possible_cause": self.cause(stage, m, used),
            "confidence": "RECORDED" if stage != "NOT_IN_A_RECORDED_PLACE" else "PARTLY_RECORDED",
        }  # fmt: skip

    @staticmethod
    def cause(stage, m, used) -> str:
        """A hypothesis. The recorded stage is the fact."""
        if used and all(r["heading_only"] or r["hollow"] for r in used):
            return "The stored target has almost no words to match"
        if stage.startswith(("KEPT", "MOVED")):
            return "The order of the candidates"
        if stage == "FOUND_BUT_NOT_KEPT":
            return "The joining of the searches"
        if m["law_first"] and m["law_first"] <= 5:
            return "The law was understood, and the section was not"
        return "The words of the question did not lead to this law"

    def unjudged(self) -> None:
        queue, counts = [], Counter()
        missed = [i for i, m in self.one.items() if not m["hit@5"]]
        for i in missed:
            laws = {metrics.law_of(k) for k in flat(self.corrected[i])}
            for n, key in enumerate(self.ranked[i][:5], 1):
                kind = self.review.get((i, n))
                name = (
                    CLASSES[kind]
                    if kind
                    else ("SAME_LAW_WRONG_SECTION" if metrics.law_of(key) in laws else "UNRELATED")
                )
                counts[name] += 1
                if kind and kind in "SCLH":
                    row = self.corpus.best(key)
                    law = self.corpus.laws[metrics.law_of(key)]
                    queue.append({
                        "question": i, "provision": key, "rank": n, "class": name,
                        "source_text": " ".join(row["text"].split())[:400],
                        "source_location": f"{law['title']}, page {row['pdf_page']}",
                        "relation_to_the_question": self.key[i]["issue"],
                        "key_wants": flat(self.corrected[i]),
                        "time_concern": law["applicability"], "area_concern": law["territory"],
                        "exceptions": "not checked", "reader_confidence": "LOW",
                        "decision": "", "lawyer": ""})  # fmt: skip
        files.write_csv("unjudged_evidence_review_queue.csv", queue)
        fixed = self.each(self.corrected)

        def scenario(kinds):
            return statistics.of(
                m["hit@5"] or any(self.review.get((i, n)) in kinds for n in range(1, 6))
                for i, m in fixed.items()
            )

        self.out["unjudged"] = {
            "places_read": 5 * len(missed), "classes": counts,
            "questions_with_plausible_evidence": sum(
                any(self.review.get((i, n)) in PLAUSIBLE for n in range(1, 6)) for i in missed),
            "if_direct_support_counted_hit@5": scenario({"S"}),
            "if_everything_plausible_counted_hit@5": scenario(PLAUSIBLE),
            "note": "A scenario for review, not a measure of accuracy",
        }  # fmt: skip

    # Concentration, pairs, languages and subjects

    def concentration(self) -> None:
        wanted = Counter(k for i in self.ids for k in {x for g in self.everything[i] for x in g})
        ranked = self.ranked
        whole = failure_audit.concentration(ranked, wanted)
        by = {}
        for name, field in (("language", "language"), ("lane", "lane"), ("topic", "topic")):
            groups = defaultdict(dict)
            for i in self.ids:
                groups[self.key[i][field]][i] = ranked[i]
            by[name] = {k: failure_audit.concentration(v, wanted)["share_of_the_most_repeated"][12]
                        for k, v in groups.items()}  # fmt: skip
        by["result"] = {
            state: failure_audit.concentration(
                {i: ranked[i] for i, m in self.one.items() if m["hit@5"] is flag}, wanted
            )["share_of_the_most_repeated"][12]
            for state, flag in (("found", True), ("missed", False))
        }  # fmt: skip
        seen, first, where = Counter(), Counter(), defaultdict(set)
        right = Counter()
        for i in self.ids:
            for n, k in enumerate(ranked[i][:5], 1):
                seen[k] += 1
                first[k] += n == 1
                where[k].add(self.key[i]["topic"])
                right[k] += any(metrics.covers(a, k) for a in flat(self.everything[i]))
        rows = [{"provision": k, "places_in_five": n, "share": n / whole["places"],
                 "first_places": first[k], "topics": len(where[k]), "key_wants_it": wanted[k],
                 "right_when_shown": right[k], "right_rate": right[k] / n}
                for k, n in seen.most_common()]  # fmt: skip
        files.write_csv("provision_frequency_audit.csv", rows)
        laws = Counter()
        for k, n in seen.items():
            laws[metrics.law_of(k)] += n
        want = Counter(k for i in self.ids for k in {metrics.law_of(x)
                                                     for x in flat(self.everything[i])}
        )  # fmt: skip
        good = Counter()
        for k, n in right.items():
            good[metrics.law_of(k)] += n
        files.write_csv("instrument_frequency_audit.csv", [
            {"instrument": k, "places_in_five": n, "share": n / whole["places"],
             "questions_that_want_it": want[k], "right_when_shown": good[k]}
            for k, n in laws.most_common()])  # fmt: skip
        top = rows[:12]
        whole["the_twelve"] = {
            "places": sum(r["places_in_five"] for r in top),
            "right": sum(r["right_when_shown"] for r in top),
            "list": [{k: r[k] for k in ("provision", "places_in_five", "key_wants_it",
                                        "right_when_shown")} for r in top]}  # fmt: skip
        whole["by"] = by
        whole["laws"] = [{"law": k, "share": n / whole["places"], "wanted_by": want[k]}
                         for k, n in laws.most_common(8)]  # fmt: skip
        self.out["concentration"] = whole

    def pairs(self) -> None:
        older = {i: [x["key"] for x in p["ranked"]] for i, p in self.older.items()}

        def compare(groups, ids):
            ids = [i for i in ids if groups[i]]
            a, b = ([metrics.question(r[i], groups[i]) for i in ids]
                    for r in (self.ranked, older))  # fmt: skip
            out = statistics.paired([m["hit@5"] for m in a], [m["hit@5"] for m in b])
            for name, value in (("mrr", lambda m: 1 / m["first"] if m["first"] else 0.0),
                                ("recall@10", lambda m: m["recall@10"])):  # fmt: skip
                out[name + "_difference"] = statistics.mean(
                    [value(x) - value(y) for x, y in zip(a, b, strict=True)])  # fmt: skip
            return out

        views = {
            "original": compare(self.original, self.ids),
            "corrected": compare(self.corrected, self.ids),
            "core": compare(self.core_held, self.ids),
            "direct_80": compare(self.corrected, self.lane["retrieval_candidate"]),
            "high_confidence": compare(self.sure, self.ids),
            "tenancy": compare(self.corrected, self.of("topic", "Tenancy and eviction")),
        }
        for x in ("English", "Urdu", "Roman Urdu"):
            views[x] = compare(self.corrected, self.of("language", x))
        self.out["pairs"] = views

    def of(self, field, value) -> list[str]:
        return [i for i in self.ids if self.key[i][field] == value]

    def parts(self) -> None:
        names = ("hit@1", "hit@5", "hit@10", "hit@20", "instrument_hit@5", "recall@10", "mrr",
                 "right_instrument_wrong_provision@5")  # fmt: skip
        out = {}
        for field in ("language", "topic", "lane"):
            out[field] = {}
            for value in dict.fromkeys(self.key[i][field] for i in self.ids):
                ids = self.of(field, value)
                row = {}
                for name, groups in (("original", self.original), ("corrected", self.corrected),
                                     ("core", self.core_held)):  # fmt: skip
                    m = self.score(groups, ids) if any(groups[i] for i in ids) else None
                    row[name] = m and {"questions": m["questions"], **{n: m[n] for n in names}}
                row["statement_positive"] = statistics.of(
                    self.official[i]["evidence_assessment"] in safety_audit.POSITIVE for i in ids
                )
                row["reached_by_any_search"] = statistics.of(
                    failure_audit.best(failure_audit.union(self.traces[i])
                                       | set(self.ranked[i]), flat(self.corrected[i])) is not None
                    for i in ids if self.corrected[i])  # fmt: skip
                out[field][value] = row
        fixed = self.each(self.corrected)
        weights = Counter(self.key[i]["topic"] for i in fixed)
        out["language_with_equal_topics"] = {}
        for x in ("English", "Urdu", "Roman Urdu"):
            total = 0.0
            for topic, n in weights.items():
                hits = [
                    m["hit@5"]
                    for i, m in fixed.items()
                    if self.key[i]["topic"] == topic and self.key[i]["language"] == x
                ]
                total += n * (sum(hits) / len(hits) if hits else 0)
            out["language_with_equal_topics"][x] = total / sum(weights.values())
        out["topics_by_language"] = Counter(
            f"{self.key[i]['topic']} | {self.key[i]['language']}" for i in fixed)  # fmt: skip
        self.out["parts"] = out
        self.tenancy(fixed)

    def tenancy(self, fixed) -> None:
        ids = [i for i in self.of("topic", "Tenancy and eviction") if i in fixed]
        home = "srpo-1979"
        wants = {i: {metrics.law_of(k) for k in flat(self.corrected[i])} for i in ids}
        top = Counter(k for i in ids for k in self.ranked[i][:5])
        sections = Counter(k for i in ids for k in set(flat(self.corrected[i]))
                           if k.startswith(home))  # fmt: skip
        self.out["tenancy"] = {
            "questions": len(ids),
            "key_wants_the_rent_ordinance": sum(home in w for w in wants.values()),
            "rent_ordinance_in_first_five": sum(any(
                k.startswith(home) for k in self.ranked[i][:5]) for i in ids),
            "places_in_five_from_it": sum(n for k, n in top.items() if k.startswith(home)),
            "places_in_five": sum(top.values()),
            "sections_shown_most": [(k, n, sections[k]) for k, n in top.most_common(8)],
            "sections_wanted_most": [(k, n, top[k]) for k, n in sections.most_common(12)],
            "a_random_pick_of_five_sections_would_hit": self.lucky(ids, home),
        }  # fmt: skip

    def lucky(self, ids, home) -> float:
        """The chance to hit a wanted section with five random sections of the right law."""
        size = len({k for k in self.corpus.by_key if re.fullmatch(home + r":s\d+(-[A-Z])?", k)})
        chances = []
        for i in ids:
            wanted = len({k for k in flat(self.corrected[i]) if k.startswith(home)})
            miss = 1.0
            for n in range(5):
                miss *= max(0, size - wanted - n) / (size - n)
            chances.append(1 - miss)
        return sum(chances) / len(chances)

    def details(self) -> None:
        """Measured facts about the most repeated provisions, tenancy and the older run."""
        top = [r["provision"] for r in self.out["concentration"]["the_twelve"]["list"]]
        length = {k: len(self.corpus.best(k)["text"].split()) for k in
                  {x for keys in self.ranked.values() for x in keys[:5]}}  # fmt: skip
        every = [len(r["text"].split()) for r in self.corpus.rows if r["candidate"]]
        rows, sources = [], Counter()
        for k in top:
            where = [(i, n) for i in self.ids for n, x in enumerate(self.ranked[i][:5], 1)
                     if x == k]  # fmt: skip
            for i, _ in where:
                found = {c for c, keys in self.traces[i]["channels"].items() if k in keys}
                words = any(c.endswith("expansion") for c in found)
                plain = any(not c.endswith("expansion") for c in found)
                sources["both" if words and plain else "vocabulary_only" if words else
                        "question_only" if plain else "not_recorded"] += 1  # fmt: skip
            rows.append({
                "provision": k, "words": length[k], "ranks": Counter(n for _, n in where),
                "language": Counter(self.key[i]["language"] for i, _ in where),
                "lane": Counter(self.key[i]["lane"] for i, _ in where),
                "topic": Counter(self.key[i]["topic"] for i, _ in where),
                "in_found_questions": sum(self.one.get(i, {}).get("hit@5") is True
                                          for i, _ in where),
                "in_missed_questions": sum(self.one.get(i, {}).get("hit@5") is False
                                           for i, _ in where),
                "key_wants_it_as_core": sum(any(k in g for g in self.core_held[i])
                                            for i in self.ids),
            })  # fmt: skip
        files.write_csv("repeated_provisions_detail.csv", rows)
        laws_seen = {metrics.law_of(k) for keys in self.ranked.values() for k in keys[:5]}
        tenancy = Counter()
        for i in self.of("topic", "Tenancy and eviction"):
            m = metrics.question(self.ranked[i], self.corrected[i])
            if not m["hit@5"]:
                wanted = flat(self.corrected[i])
                tenancy[failure_audit.stage(failure_audit.places(
                    wanted, self.traces[i], self.ranked[i]))] += 1  # fmt: skip
        both = Counter()
        same = deep = 0
        for i in self.ids:
            new, old = self.official[i], self.older[i]
            same += new["input_sha256"] == old["input_sha256"]
            deep += len(new["ranked"]) == len(old["ranked"])
            if self.original[i]:
                a = self.one[i]["hit@5"]
                b = metrics.question([x["key"] for x in old["ranked"]], self.original[i])["hit@5"]
                both["both" if a and b else "neither" if not a and not b else "one"] += 1
        self.out["details"] = {
            "median_words_of_the_twelve": statistics.quantile([length[k] for k in top], 0.5),
            "median_words_of_the_other_results": statistics.quantile(
                [n for k, n in length.items() if k not in top], 0.5),
            "median_words_of_all_provisions": statistics.quantile(every, 0.5),
            "which_searches_brought_the_twelve": sources, "laws_in_first_five": len(laws_seen),
            "rent_ordinance_outside_tenancy": sum(
                k.startswith("srpo-1979") for i in self.ids for k in self.ranked[i][:5]
                if self.key[i]["topic"] != "Tenancy and eviction"),
            "income_tax_places": sum(k.startswith("ito-2001") for keys in self.ranked.values()
                                     for k in keys[:5]),
            "tenancy_stages": tenancy,
            "tenancy_clarify": sum(self.actions[i] == "CLARIFY_FIRST" for i in
                                   self.of("topic", "Tenancy and eviction")),
            "older_run": {"same_words": same, "same_depth": deep, **both},
        }  # fmt: skip

    def judged_targets(self) -> None:
        speed = files.load(files.RESULTS / "performance_metrics.json")
        self.out["targets"] = {
            profile: {name: {"value": m[name]["value"], "ci95": m[name]["ci95"], "target": t,
                             "result": statistics.against(m[name]["value"], m[name]["ci95"], t)}
                      for name, t in TARGETS.items()}
            for profile, m in self.profile.items() if "questions" in m
        }  # fmt: skip
        for view in ("A_original_with_controls", "C_corrected_with_controls"):
            m = self.out["safety"][view]
            self.out["targets"][view] = {
                x: {**m[x], "target": 0.05, "result": statistics.against(
                    m[x]["value"], m[x]["ci95"], 0.05, below=True)}
                for x in ("false_positive_rate", "false_discovery_rate")}  # fmt: skip
        times = [r["wall_ms"] for r in self.official.values()]
        self.out["speed"] = {"p95_ms": statistics.quantile(times, 0.95),
                             "published": speed["wall_ms"]["p95"],
                             "ci95": speed["p95_ci95"]}  # fmt: skip

    def run(self) -> dict:
        self.review = read_review()
        self.profile = self.profiles()
        self.one = self.each(self.original)
        files.write_json("independent_metrics.json", self.profile)
        files.write_csv("scoring_profile_comparison.csv", [
            {"profile": k, "questions": m.get("questions"), **{
                n: round(v["value"], 4) if isinstance(v, dict) and v["value"] is not None else v
                for n, v in m.items() if n != "questions"}}
            for k, m in self.profile.items()])  # fmt: skip
        for step in (self.reproduction, self.discrepancies, self.populations,
                     self.completeness, self.headline,
                     self.safety, self.failures, self.unjudged, self.concentration, self.pairs,
                     self.parts, self.details, self.judged_targets):  # fmt: skip
            step()
        files.write_json("analysis.json", self.out)
        return self.out
