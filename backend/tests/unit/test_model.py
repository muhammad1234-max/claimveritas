import pytest
from pydantic import BaseModel, ValidationError

from app.api.schemas import Verdict
from app.core.model import MockModelClient, ModelClient


def test_mock_client_validates_structured_outputs_without_network():
    class Assessment(BaseModel):
        verdict: Verdict

    mock = MockModelClient([{"verdict": "SUPPORTED"}, {"verdict": "invented-verdict"}])
    client: ModelClient = mock
    result = client.complete(prompt="Synthetic fixture only", response_schema=Assessment)
    assert result.verdict == Verdict.SUPPORTED
    with pytest.raises(ValidationError):
        client.complete(prompt="Untrusted response", response_schema=Assessment)
    with pytest.raises(RuntimeError, match="No scripted"):
        client.complete(prompt="No response remains", response_schema=Assessment)
    assert mock.calls == 2
