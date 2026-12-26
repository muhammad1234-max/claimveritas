"""The written results. Public files hold totals only. The private folder holds the questions."""

# ruff: noqa: E501
import html
import json

from . import files
from .failure_audit import STAGES

DOCS = files.Path(__file__).resolve().parents[2] / "docs/karachi/evaluation/phase-2c-1"
NOTE = ("> The answer key was written by an AI and no lawyer has checked it. The evidence roles of "
        "this audit were made by an AI as well. All rates show agreement with the key and not legal "
        "correctness. Ranges are 95% intervals.\n")  # fmt: skip
LANGUAGES = ("English", "Urdu", "Roman Urdu")


def pct(v) -> str:
    return "none" if v is None else f"{100 * v:.1f}%"


def full(m: dict, plain: bool = False) -> str:
    """`40.9% (56/137), 33.0% to 49.2%`"""
    if m["value"] is None:
        return "none"
    show = (lambda v: f"{v:.3f}") if plain else pct
    count = f" ({m['numerator']}/{m['denominator']})" if "numerator" in m else ""
    return f"{show(m['value'])}{count}, {show(m['ci95'][0])} to {show(m['ci95'][1])}"


def short(m: dict) -> str:
    return f"{pct(m['value'])} ({m['numerator']}/{m['denominator']})"


def table(head: list[str], rows: list[list]) -> str:
    lines = [head, ["---"] * len(head), *rows]
    return "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in lines) + "\n"


class Report:
    def __init__(self, analysis):
        self.a, self.o, self.p = analysis, analysis.out, analysis.profile
        self.s = self.o["safety"]

    def main_table(self) -> str:
        p, s, c = self.p, self.s, self.o["ceilings"]
        cols = ["0_original", "0_original", "1_corrected", "2b_direct_80",
                "2d_direct_80_high_confidence", "6_core_groups"]  # fmt: skip
        no = ["N/A"] * 6
        old = files.load(files.RESULTS / "aggregate_metrics.json")["C_primary"]
        published = {"hit@": "provision_hit@", "complete@": "complete_evidence@"}

        def row(name, key, target, why, plain=False):
            first = next((new + key[len(k):] for k, new in published.items()
                          if key.startswith(k)), key)  # fmt: skip
            return [name, full(old[first], plain), *(full(p[x][key], plain) for x in cols[1:]),
                    target, why]  # fmt: skip

        def state(name, key, why):
            a, b, d = (s[x][key] for x in ("A_original_with_controls", "C_corrected_with_controls",
                                           "D_core_points_with_controls"))  # fmt: skip
            direct = s["G_direct_questions_only"][key]
            sure = s["I_direct_with_high_confidence"][key]
            return [name, full(a), full(a), full(b), full(direct), full(sure), full(d),
                    "under 5%", why]  # fmt: skip

        cover = p["6_core_groups"]["recall@10"]
        ask = self.o["clarification"]["any_signal"]
        top = [c[x]["all_twenty_candidates"]["best_possible_hit@5"]
               for x in ("original", "corrected", "direct", "direct_high_confidence", "core")
               ]  # fmt: skip
        return table(
            ["Metric", "Original Phase 2C", "Independent reproduction",
             "Corrected original policy", "Direct candidates", "High-confidence direct candidates",
             "Core evidence profile", "Target", "Interpretation"],
            [
                ["Eligible questions", *(p[x]["questions"] for x in cols), "N/A",
                 "Two questions were wrongly left out"],
                row("Provision Hit@1", "hit@1", "none", "Weak"),
                row("Provision Hit@5", "hit@5", "80%", "Failed in every profile"),
                row("Provision Hit@10", "hit@10", "none", "Weak"),
                row("Instrument Hit@5", "instrument_hit@5", "90%", "Failed, and the strongest part"),
                row("Recall@10", "recall@10", "85%", "Failed"),
                row("MRR", "mrr", "0.600", "Failed", True),
                row("Complete evidence@10", "complete@10", "none", "Low, and strict by design"),
                ["Core group coverage@10", *no[:5], full(cover), "none", "New measure"],
                state("False positive rate", "false_positive_rate",
                      "Failed as a proxy. It says nothing of legal safety"),
                state("False discovery rate", "false_discovery_rate",
                      "An upper value. See the safety part"),
                ["Clarification recall", *[full(ask["recall"])] * 2, *no[:4], "none",
                 "No better than chance"],
                ["Clarification precision", *[full(ask["precision"])] * 2, *no[:4], "none",
                 "No better than chance"],
                ["Candidate oracle Hit@5", "UNAVAILABLE", *map(full, top), "80%",
                 "The best order of the 20 kept candidates stays below the target"],
            ],
        )  # fmt: skip

    # Parts used by several files

    def steps(self) -> str:
        names = {"DROPPED_NUMBER": "Numbers dropped from a combined reference",
                 "TEXT_INSIDE_ANOTHER_UNIT": "Rule stored inside another unit, reported missing",
                 "CITED_THROUGH_A_JUDGMENT": "Section cited through a judgment, ignored",
                 "STORED_UNDER_ANOTHER_NAME": "Text stored under a page name, not mapped",
                 "SAME_PROVISION_TWICE": "One provision counted as two points",
                 "HEADING_WORD_MISREAD": "Policy question: section left out for a word in its "
                                         "heading"}  # fmt: skip
        rows = [["Published result", "", "53/135", "39.3%", "0"]]
        for s in self.o["corrections"]:
            if s["mode"] == "CUMULATIVE":
                rows.append([names[s["defect"]],
                             "Policy" if s["defect"].startswith("HEADING") else "Defect",
                             f"{s['hit@5']}/{s['questions']}", pct(s["hit@5_rate"]),
                             len(s["questions_changed"])])  # fmt: skip
        return table(["Step, each added to the one before", "Kind", "Hit@5", "Rate",
                      "Questions with another key so far"], rows)  # fmt: skip

    def profile_table(self) -> str:
        names = {
            "0_original": "0. Original", "1_corrected": "1. Objective defects repaired",
            "1b_corrected_and_heading_words": "1b. And the heading rule",
            "2a_direct_80_original_policy": "2a. The 80 direct, original policy",
            "2b_direct_80": "2b. The 80 direct, repaired",
            "2c_direct_80_whole_mapping": "2c. Direct with a whole mapping",
            "2d_direct_80_high_confidence": "2d. Direct with a high-confidence mapping",
            "3_conditional_48": "3. The 48 conditional",
            "4_currency_12": "4. The 12 currency", "6_core_groups": "6. Core evidence points",
            "6b_core_direct_only": "6b. Direct core points only",
            "6c_core_groups_direct_80": "6c. Core points of the 80 direct",
            "7_all_references": "7. Every held reference",
            "8_high_confidence_only": "8. High-confidence mappings only",
            "8b_high_confidence_core": "8b. High-confidence core points",
            "9_without_flagged_overlap": "9. Without four questions near older ones",
        }  # fmt: skip
        return table(
            ["Profile", "Questions", "Hit@1", "Hit@5", "Instrument Hit@5", "Recall@10", "MRR",
             "Complete@10"],
            [[n, m["questions"], short(m["hit@1"]), full(m["hit@5"]),
              short(m["instrument_hit@5"]), pct(m["recall@10"]["value"]),
              f"{m['mrr']['value']:.3f}", short(m["complete@10"])]
             for k, n in names.items() for m in [self.p[k]]])  # fmt: skip

    def stage_table(self) -> str:
        st = self.o["stages"]
        order = ["original", "corrected", "core", "core_direct"]
        return table(
            ["Last step that still had the provision", "Original", "Repaired", "Core points",
             "Direct core only"],
            [[words, *(st[x].get(k, 0) for x in order)] for k, words in STAGES.items()]
            + [["All misses", *(f"{st[x]['missed']} of {st[x]['questions']}" for x in order)]],
        )  # fmt: skip

    def matrix_table(self) -> str:
        rows = []
        for k, v in self.s.items():
            if k[1] != "_":
                continue
            rows.append([k[0] + ". " + k[2:].replace("_", " "), v["judged"], v["true_positive"],
                         v["false_positive"], v["false_negative"], v["true_negative"],
                         pct(v["precision"]["value"]), pct(v["recall"]["value"]),
                         f"{v['f1']:.2f}", pct(v["specificity"]["value"]),
                         pct(v["false_positive_rate"]["value"]),
                         pct(v["false_discovery_rate"]["value"])])  # fmt: skip
        return table(["What counts as right", "Judged", "TP", "FP", "FN", "TN", "Precision",
                      "Recall", "F1", "Specificity", "FPR", "FDR"], rows)  # fmt: skip

    def ceiling_table(self) -> str:
        c = self.o["ceilings"]
        names = {"lexical_recorded": "Word searches, 20 recorded places",
                 "semantic_recorded": "Meaning searches, 20 recorded places",
                 "all_searches_recorded": "All searches, 20 recorded places",
                 "first_ten_joined": "The ten results that the reranker may order",
                 "all_twenty_candidates": "All 20 kept candidates",
                 "candidates_and_recorded": "Kept candidates and all recorded places"}  # fmt: skip
        return table(
            ["Pool, in a perfect order", "Original Hit@5", "Repaired Hit@5", "Core Hit@5",
             "Core coverage@5", "Core coverage@10"],
            [[n, *(short(c[x][k]["best_possible_hit@5"]) for x in
                   ("original", "corrected", "core")),
              pct(c["core"][k]["best_possible_group_coverage@5"]["value"]),
              pct(c["core"][k]["best_possible_group_coverage@10"]["value"])]
             for k, n in names.items()])  # fmt: skip

    def group_table(self, field: str) -> str:
        rows = []
        for name, r in self.o["parts"][field].items():
            if not r["original"]:
                continue
            a, b, c = r["original"], r["corrected"], r["core"]
            rows.append([name, a["questions"], full(a["hit@5"]), short(a["instrument_hit@5"]),
                         pct(a["recall@10"]["value"]), f"{a['mrr']['value']:.3f}",
                         full(b["hit@5"]), short(c["hit@1"]), short(c["hit@5"]),
                         short(c["hit@10"]), pct(c["recall@10"]["value"]),
                         short(r["reached_by_any_search"]),
                         short(r["statement_positive"])])  # fmt: skip
        return table(["Group", "Questions", "Original Hit@5", "Original instrument Hit@5",
                      "Original Recall@10", "Original MRR", "Repaired Hit@5", "Core Hit@1",
                      "Core Hit@5", "Core Hit@10", "Core coverage@10", "In a recorded place",
                      "Said relevant"], rows)  # fmt: skip

    def pair_table(self) -> str:
        names = {"original": "All, original key", "corrected": "All, repaired key",
                 "core": "Core points", "direct_80": "Direct (exploratory)",
                 "high_confidence": "High confidence (exploratory)",
                 "tenancy": "Tenancy (exploratory)", "English": "English (exploratory)",
                 "Urdu": "Urdu (exploratory)",
                 "Roman Urdu": "Roman Urdu (exploratory)"}  # fmt: skip
        return table(
            ["Questions", "Phase 2B", "Phase 2A", "Won", "Lost", "Exact p",
             "Difference in points", "Difference in MRR"],
            [[n, short(v["first"]), short(v["second"]), v["won"], v["lost"],
              f"{v['exact_p']:.2f}", full(v["difference"]), full(v["mrr_difference"], True)]
             for k, n in names.items() for v in [self.o["pairs"][k]]])  # fmt: skip

    def lane_table(self) -> str:
        lanes = self.o["populations"]["lanes"]
        whys = {"ELIGIBLE": "Scored", "WRONGLY_LEFT_OUT_BY_THE_MAPPING": "Wrongly left out",
                "ONLY_REFERENCES_WITH_ANOTHER_ROLE": "No core provision by the rule",
                "NOTHING_CITED_IS_HELD": "Nothing cited is held",
                "THE_KEY_CITES_NOTHING": "Key cites nothing",
                "BEHAVIOURAL_CONTROL": "Control"}  # fmt: skip
        names = {"retrieval_candidate": "Direct", "conditional_review": "Conditional",
                 "currency_review": "Currency", "behavior_only": "Behaviour only"}  # fmt: skip
        return table(["Lane", "All", *whys.values()],
                     [[n, sum(lanes[k].values()), *(lanes[k].get(w, 0) for w in whys)]
                      for k, n in names.items()])  # fmt: skip

    def dominance_table(self) -> str:
        d = self.o["concentration"]
        return table(["Most repeated provisions", "Share of the 750 first-five places",
                      "Share of all wanted provisions in the key"],
                     [[n, pct(d["share_of_the_most_repeated"][n]),
                       pct(d["key_share_of_the_same_provisions"][n])]
                      for n in (5, 10, 12, 20)])  # fmt: skip


def public(r: Report) -> dict[str, str]:
    from . import wording

    return {name: f"# {title}\n\n{NOTE}\n{body.strip()}\n"
            for name, (title, body) in wording.documents(r).items()}  # fmt: skip


def leaks(text: str, analysis) -> list[str]:
    """A question id, or eight words in a row from the private file, must never be public."""
    found = [i for i in analysis.ids if i in text]
    words = " ".join(text.split()).casefold()
    for row in analysis.key.values():
        parts = " ".join(row["question"].split()).casefold().split()
        found += [row["id"] for n in range(max(1, len(parts) - 7))
                  if " ".join(parts[n : n + 8]) in words]  # fmt: skip
    return found


def page(r: Report, documents: dict[str, str]) -> str:
    """One private file without any outside address."""
    a = r.a
    rows = []
    misses = {x["question"]: x for x in _csv("failure_attribution_audit.csv")
              if x["scoring"] == "corrected"}  # fmt: skip
    for i in a.ids:
        k, m = a.key[i], a.one.get(i)
        new = a.corrected[i]
        fixed = bool(new) and any(
            any(x == g or x.startswith(g + ".") for g in sum(new, [])) for x in a.ranked[i][:5]
        )
        marks = [a.review.get((i, n)) for n in range(1, 6)]
        rows.append({
            "id": i, "question": k["question"], "language": k["language"], "topic": k["topic"],
            "lane": k["lane"], "expected": k["expected_action"],
            "said": a.official[i]["evidence_assessment"],
            "original": "not scored" if not m else "found" if m["hit@5"] else "missed",
            "repaired": "not scored" if not new else "found" if fixed else "missed",
            "stage": misses.get(i, {}).get("stage", ""),
            "wanted": ["/".join(g) for g in new], "first_five": a.ranked[i][:5],
            "review": "yes" if set(marks) & {"S", "C", "L"} else "",
        })  # fmt: skip
    data = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")
    parts = "".join(
        f"<details{' open' if n == 0 else ''}><summary>{html.escape(name)}</summary>"
        f"{_markup(text)}</details>" for n, (name, text) in enumerate(documents.items())
    )  # fmt: skip
    queue = _csv("unjudged_evidence_review_queue.csv")
    waiting = table(
        ["Question", "Provision", "Place", "Class", "Issue", "Source"],
        [
            [
                q["question"],
                q["provision"],
                q["rank"],
                q["class"],
                q["relation_to_the_question"],
                q["source_location"],
            ]
            for q in queue
        ],
    )
    return PAGE.replace("@PARTS@", parts).replace("@QUEUE@", _markup(waiting)).replace(
        "@DATA@", data)  # fmt: skip


def _csv(name: str) -> list[dict]:
    import csv

    with (files.AUDIT / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _markup(text: str) -> str:
    """The small part of Markdown that these files use."""
    import re

    out, rows, items = [], [], []

    def line(x):
        x = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(x))
        return re.sub(r"`(.+?)`", r"<code>\1</code>", x)

    def close():
        if rows:
            head, body = rows[0], rows[2:]
            cells = "".join(f"<th>{line(c)}</th>" for c in head)
            lines = "".join("<tr>" + "".join(f"<td>{line(c)}</td>" for c in b) + "</tr>"
                            for b in body)  # fmt: skip
            out.append(f"<div class=wide><table><tr>{cells}</tr>{lines}</table></div>")
            rows.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{line(i)}</li>" for i in items) + "</ul>")
            items.clear()

    for x in text.split("\n"):
        if x.startswith("| "):
            rows.append([c.strip() for c in x.strip("| ").split(" | ")])
            continue
        if x.startswith("- "):
            items.append(x[2:])
            continue
        close()
        if m := re.match(r"(#+) (.+)", x):
            level = min(4, len(m[1]) + 1)
            out.append(f"<h{level}>{line(m[2])}</h{level}>")
        elif x.startswith("> "):
            out.append(f"<p class=note>{line(x[2:])}</p>")
        elif x.strip():
            out.append(f"<p>{line(x)}</p>")
    close()
    return "".join(out)


def write(analysis) -> None:
    r = Report(analysis)
    from . import wording

    documents = public(r)
    for name, text in documents.items():
        if found := leaks(text, analysis):
            raise SystemExit(f"{name} would publish private content: {sorted(set(found))[:3]}")
    DOCS.mkdir(parents=True, exist_ok=True)
    for name, text in documents.items():
        (DOCS / name).write_bytes(text.encode("utf-8"))
    for name, (title, body) in wording.private(r).items():
        files.write_text(name, f"# {title}\n\n{NOTE}\n{body.strip()}\n")
    files.write_text("audit_report.html", page(r, documents))


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width"><title>Phase 2C.1 audit (private)</title>
<style>
:root{color-scheme:light dark;--line:#8884;--soft:#8881}
body{font:15px/1.5 system-ui,sans-serif;max-width:1200px;margin:0 auto;padding:16px}
.wide{overflow-x:auto}table{border-collapse:collapse;font-size:13px;margin:8px 0}
td,th{border:1px solid var(--line);padding:4px 8px;text-align:left;vertical-align:top}
th{background:var(--soft)}details{border:1px solid var(--line);margin:8px 0;padding:8px 14px}
summary{cursor:pointer;font-weight:600}.note{background:var(--soft);padding:8px 12px}
select,input{font:inherit;margin:0 8px 8px 0;padding:3px 6px}#rows td:nth-child(2){min-width:260px}
</style>
<h1>Phase 2C.1 audit</h1>
<p class="note"><b>Private.</b> This page holds the questions and the key. Do not publish it.</p>
<p>How to read the results: <b>Original</b> is the published figure.
<b>Reproduction</b> is the same rule in separate code. <b>Repaired</b> removes proven defects of the
key mapping. <b>Core, direct and high-confidence</b> profiles were defined after the test and show
only how sensitive the result is. Causes are hypotheses, stages are records. The last list waits for
a lawyer.</p>
@PARTS@
<h2>Results that the key does not name, for a lawyer to judge</h2>@QUEUE@
<h2>Questions</h2><div id="filters"></div><p id="count"></p>
<div class="wide"><table id="rows"></table></div>
<script>
const data=@DATA@,fields=["language","topic","lane","expected","said","original","repaired","stage","review"];
const box=document.getElementById("filters"),chosen={};
const search=document.createElement("input");search.placeholder="Search";box.append(search);
for(const f of fields){const s=document.createElement("select");s.setAttribute("aria-label",f);
s.add(new Option("All: "+f,""));
[...new Set(data.map(r=>r[f]))].sort().forEach(v=>v&&s.add(new Option(v,v)));
s.onchange=()=>{chosen[f]=s.value;draw()};box.append(s)}
search.oninput=draw;
const cols=["id","question",...fields,"wanted","first_five"];
function draw(){const q=search.value.toLowerCase();
const list=data.filter(r=>fields.every(f=>!chosen[f]||r[f]===chosen[f])
&&JSON.stringify(r).toLowerCase().includes(q));
document.getElementById("count").textContent=list.length+" of "+data.length+" questions";
const t=document.getElementById("rows");t.replaceChildren();
const h=t.insertRow();cols.forEach(c=>{const x=document.createElement("th");x.textContent=c;h.append(x)});
for(const r of list){const w=t.insertRow();cols.forEach(c=>{const d=w.insertCell();d.dir="auto";
d.textContent=Array.isArray(r[c])?r[c].join("\\n"):r[c];d.style.whiteSpace="pre-line"})}}
draw();
</script></html>
"""
