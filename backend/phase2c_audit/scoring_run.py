"""Everything after the roles are locked. It reads sealed files and never searches."""

import json
from collections import Counter, defaultdict

from . import eligibility as fit
from . import failure_audit, files, safety_audit, statistics
from . import independent_metrics as metrics
from .corpus import Corpus

LANES = {"answer": "ANSWER_WITH_LIMITS", "clarify": "CLARIFY_FIRST",
         "verify": "VERIFY_CURRENT_SOURCE"}  # fmt: skip


class Audit:
    def __init__(self):
        manifest = files.load(files.AUDIT / "reference_role_manifest.json")
        for name, digest in manifest["files"].items():
            if files.sha256(files.AUDIT / name) != digest:
                raise SystemExit(f"{name} changed after the roles were locked")
        self.corpus = Corpus()
        self.key = {r["id"]: r for r in files.lines(files.KEY)}
        self.ids = sorted(self.key)
        self.mapped = {r["id"]: r for r in files.lines(files.MAPPED)}
        located = files.load(files.AUDIT / "annotations/located_v1.json")
        self.misread = {f"{x['law']}:{x['unit']}" for x in located["false_heading_roles"]}
        self.rows = defaultdict(list)
        for r in files.lines(files.AUDIT / "pinpoints.jsonl"):
            top = self.corpus.best(r["accepted"][0]) if r["accepted"] else None
            r["step"] = fit.step_of(r)
            r["policy_role"] = r["original_role"] if r["original_accepted"] else fit.policy_role(
                r, self.corpus.laws, (top or {}).get("heading") or "")  # fmt: skip
            self.rows[r["question"]].append(r)
        self.official = self.load(files.RESULTS)
        self.older = self.load(files.RESULTS / "baseline_2a")
        self.traces = {t["id"]: t for t in files.lines(files.RESULTS / "retrieval_traces.jsonl")}
        self.ranked = {i: [x["key"] for x in p["ranked"]] for i, p in self.official.items()}
        self.actions = {i: self.key[i]["expected_action"] for i in self.ids}
        self.flagged = set(files.load(files.RESULTS / "overlap_analysis.json")["flagged"])
        self.controls = {i for i in self.ids if fit.control(self.actions[i])}
        self.lane = defaultdict(list)
        for i in self.ids:
            self.lane[self.key[i]["lane"]].append(i)
        self.build()

    @staticmethod
    def load(folder):
        return {r["id"]: r for r in files.lines(folder / "predictions.jsonl")}

    def build(self) -> None:
        """The groups of every profile. A control never has any."""

        def each(make):
            return {i: [] if i in self.controls else make(self.rows[i]) for i in self.ids}

        self.original = each(fit.original_groups)
        self.corrected = each(lambda r: fit.corrected_groups(r, set(fit.STEPS), self.misread))
        self.core = {i: fit.core(self.rows[i]) for i in self.ids}
        self.core_held = {i: [] if i in self.controls else self.core[i].held for i in self.ids}
        self.core_direct = {i: [] if i in self.controls else self.core[i].direct for i in self.ids}
        self.everything = each(fit.every_reference)
        self.sure = {i: fit.high_confidence(self.rows[i], self.corrected[i]) for i in self.ids}
        self.sure_core = {i: fit.high_confidence(self.rows[i], self.core_held[i])
                          for i in self.ids}  # fmt: skip

    def score(self, groups, ids=None, ranked=None, every=None) -> dict:
        ranked = ranked or self.ranked
        chosen = [i for i in (ids or self.ids) if groups[i]]
        return metrics.total([
            metrics.question(ranked[i], groups[i], every(i) if every else None) for i in chosen
        ])  # fmt: skip

    def missing_counts(self, ids, groups) -> dict:
        """The same measure when a question without a held target counts as a miss."""
        hit = {i: metrics.question(self.ranked[i], groups[i])["hit@5"] if groups[i] else False
               for i in ids}  # fmt: skip
        return statistics.of(hit.values())

    # Profiles

    def profiles(self) -> dict:
        eighty, conditional = self.lane["retrieval_candidate"], self.lane["conditional_review"]
        currency = [i for i in self.ids if self.actions[i] == "VERIFY_CURRENT_SOURCE"]
        whole = {i for i in self.ids if self.corrected[i] and all(
            r["accepted"] for r in self.rows[i] if r["via"] == "STATUTE")}  # fmt: skip
        sure = {i for i in self.ids if self.corrected[i]
                and len(self.sure[i]) == len(self.corrected[i])}  # fmt: skip
        full_core = lambda i: self.core[i].all  # noqa: E731
        return {
            "0_original": self.score(self.original),
            "1_corrected": self.score(self.corrected),
            "1b_corrected_and_heading_words": self.score({
                i: [] if i in self.controls else fit.corrected_groups(
                    self.rows[i], {*fit.STEPS, fit.HEADING_STEP}, self.misread)
                for i in self.ids}),
            "2a_direct_80_original_policy": self.score(self.original, eighty),
            "2b_direct_80": self.score(self.corrected, eighty),
            "2c_direct_80_whole_mapping": self.score(self.corrected, sorted(whole & set(eighty))),
            "2d_direct_80_high_confidence": self.score(self.corrected, sorted(sure & set(eighty))),
            "3_conditional_48": self.score(self.corrected, conditional),
            "4_currency_12": self.score(self.corrected, currency),
            "6_core_groups": self.score(self.core_held, every=full_core),
            "6b_core_direct_only": self.score(self.core_direct),
            "6c_core_groups_direct_80": self.score(self.core_held, eighty, every=full_core),
            "7_all_references": self.score(self.everything),
            "8_high_confidence_only": self.score(self.sure),
            "8b_high_confidence_core": self.score(self.sure_core),
            "9_without_flagged_overlap": self.score(
                self.corrected, [i for i in self.ids if i not in self.flagged]),
            "direct_80_counting_missing_as_miss": {
                "hit@5": self.missing_counts(eighty, self.corrected)},
        }  # fmt: skip

    def corrections(self) -> list[dict]:
        """Each defect alone and then all together, so that no effect hides in another."""
        steps = [(x, {x}) for x in (*fit.STEPS, fit.HEADING_STEP)]
        built, chain = set(), []
        for x in (*fit.STEPS, fit.HEADING_STEP):
            built = built | {x}
            chain.append((x, built))
        out = []
        for mode, plan in (("ALONE", steps), ("CUMULATIVE", chain)):
            for name, chosen in plan:
                groups = {i: [] if i in self.controls else fit.corrected_groups(
                    self.rows[i], chosen, self.misread) for i in self.ids}  # fmt: skip
                m = self.score(groups)
                out.append({
                    "mode": mode, "defect": name, "questions": m["questions"],
                    "hit@5": m["hit@5"]["numerator"], "hit@5_rate": m["hit@5"]["value"],
                    "instrument_hit@5": m["instrument_hit@5"]["numerator"],
                    "recall@10": m["recall@10"]["value"], "mrr": m["mrr"]["value"],
                    "complete@10": m["complete@10"]["numerator"],
                    "questions_changed": [i for i in self.ids if sorted(map(sorted, groups[i]))
                                          != sorted(map(sorted, self.original[i]))],
                })  # fmt: skip
        return out


def lock_profiles() -> dict:
    a = Audit()
    rows = [{"question": i, "original": a.original[i], "corrected": a.corrected[i],
             "core": a.core_held[i], "core_direct": a.core_direct[i],
             "core_points_with_missing_law": a.core[i].all if i not in a.controls else 0,
             "all_references": a.everything[i], "high_confidence": a.sure[i]}
            for i in a.ids]  # fmt: skip
    path = files.write_lines("scoring_profiles.jsonl", rows)
    return files.load(files.write_json("scoring_profile_manifest.json", {
        "locked_before": "any judgement about results that the key does not name",
        "sha256": files.sha256(path)}))  # fmt: skip


def dump(value) -> str:
    return json.dumps(value, ensure_ascii=False)


__all__ = ["Audit", "Counter", "failure_audit", "lock_profiles", "safety_audit"]
