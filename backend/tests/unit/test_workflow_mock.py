import json

import pytest

from app.workflow.mock import OfflineWorkflowModel
from app.workflow.schemas import Decomposition, Selection


@pytest.mark.parametrize(
    "value",
    [
        "A first claim. Another claim.",
        "  One claim.\nSecond claim.  ",
        "Single input",
        "A😀 applies. A second claim with café applies.",
    ],
)
def test_mock_decomposition_preserves_every_input_span(value):
    response = OfflineWorkflowModel("insufficient").complete(
        prompt="Task\n" + json.dumps({"input": value}),
        response_schema=Decomposition,
    )
    previous = 0
    for claim in response.claims:
        assert value[claim.start : claim.end] == claim.text
        assert not value[previous : claim.start].strip()
        previous = claim.end
    assert not value[previous:].strip()


def test_selection_uses_only_actual_window_ids_and_offsets():
    model = OfflineWorkflowModel("supported")
    window = {
        "section_id": "unknown-to-the-model:ANNEX_XX",
        "origin": "initial_search",
        "start": 90,
        "end": 160,
        "text": "\n  A dynamically supplied source line of more than twenty characters.\n",
    }
    selected = model.complete(
        prompt="Task\n" + json.dumps({"claim": "test", "windows": [window]}),
        response_schema=Selection,
    )
    span = selected.spans[0]
    assert span.section_id == window["section_id"]
    assert window["text"][span.start - 90 : span.end - 90].strip().startswith("A dynamically")
