"""Deterministic hosted-model substitute. All source windows arrive from actual tools."""

import json
import re
from collections import defaultdict

from app.core.model import MockModelClient, MockScenario
from app.workflow.schemas import Assessment, Decomposition, Reformulation, Selection


class OfflineWorkflowModel(MockModelClient):
    """Control-flow demonstrations, with no claim of semantic entailment accuracy."""

    def __init__(self, scenario: MockScenario):
        super().__init__([])
        self.scenario = scenario
        self.selections = defaultdict(int)

    def complete(self, *, prompt, response_schema):
        payload = json.loads(prompt.rsplit("\n", 1)[-1])
        if response_schema is Decomposition:
            original = payload["input"]
            claims = []
            start = 0
            boundaries = [
                (m.start(), m.end()) for m in re.finditer(r"\n+|(?<=[.!?])\s+(?=[A-Z])", original)
            ] + [(len(original), len(original))]
            for end, next_start in boundaries:
                content = original[start:end]
                if content.strip():
                    left = start + len(content) - len(content.lstrip())
                    right = end - (len(content) - len(content.rstrip()))
                    claims.append({"text": original[left:right], "start": left, "end": right})
                start = next_start
            data = {"claims": claims, "ambiguous": False}
        elif response_schema is Selection:
            claim = payload["claim"]
            self.selections[claim] += 1
            windows = payload["windows"]
            if self.scenario == "linked":
                linked = [w for w in windows if w["origin"] == "reference_hop"]
                windows = linked[-1:] + windows[:1]
            else:
                windows = windows[:2]
            spans = []
            if not (self.scenario.startswith("retry_") and self.selections[claim] == 1):
                for window in windows:
                    # This deterministic mock chooses a substantive offered line.
                    # G4 still owns all source checks. This score is not entailment.
                    words = set(re.findall(r"\w+", claim.lower()))
                    lines = [
                        m
                        for m in re.finditer(r"[^\r\n]+", window["text"])
                        if len(m.group().strip()) >= 20
                    ]

                    def relevance(match, words=words):
                        line = match.group().lower()
                        overlap = len(words & set(re.findall(r"\w+", line)))
                        return ("shall" in line, overlap, len(line))

                    match = max(lines, key=relevance, default=None)
                    if match:
                        content = match.group()
                        start = (
                            window["start"] + match.start() + len(content) - len(content.lstrip())
                        )
                        end = min(
                            window["start"] + match.end() - len(content) + len(content.rstrip()),
                            start + 800,
                        )
                        spans.append(
                            {"section_id": window["section_id"], "start": start, "end": end}
                        )
            data = {"spans": spans}
        elif response_schema is Assessment:
            conclusion = {
                "supported": "supports",
                "contradicted": "contradicts",
                "linked": "supports",
                "retry_success": "supports",
                "review": "mixed",
            }.get(self.scenario, "insufficient")
            relation = conclusion if conclusion in {"supports", "contradicts"} else "context"
            data = {
                "conclusion": conclusion,
                "confidence": "adequate",
                "judgments": [
                    {
                        "evidence_id": e["evidence_id"],
                        "relation": relation,
                        "explanation": f"Mock {relation} judgment for {e['evidence_id']}.",
                    }
                    for e in payload["evidence"]
                ],
            }
            if self.selections[payload["claim"]] >= 2:
                self.selections[payload["claim"]] = 0
        elif response_schema is Reformulation:
            data = {"query": payload["claim"][:1460] + " requirements"}
        else:
            raise ValueError("Unsupported mock task.")
        self._responses.append(data)
        return super().complete(prompt=prompt, response_schema=response_schema)
