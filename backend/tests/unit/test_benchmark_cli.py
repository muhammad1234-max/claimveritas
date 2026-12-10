"""A persisted safety stop must not look like successful batch completion to a driver."""

import importlib.util
import json
import sys
from contextlib import contextmanager
from types import SimpleNamespace

import pytest

from tests.g2_support import ROOT


@pytest.mark.parametrize("state", ["complete", "stopped", "partial"])
def test_batch_cli_exit_status_preserves_safety_stop(state, tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location(
        "benchmark_cli_test", ROOT / "scripts/benchmark_run.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    dataset = tmp_path / "dataset.json"
    dataset.write_text('{"cases": []}', encoding="utf-8")
    (tmp_path / "benchmark.json").write_text('{"cases": [{"id": "synthetic"}]}', encoding="utf-8")
    if state == "stopped":
        (tmp_path / "stopped.json").write_text("{}", encoding="utf-8")
    store = SimpleNamespace(directory=tmp_path, accounting=lambda: {"slots_consumed": 0})
    monkeypatch.setattr(module, "SessionStore", lambda *args: store)
    monkeypatch.setattr(
        module,
        "Settings",
        lambda: SimpleNamespace(
            database_url=SimpleNamespace(get_secret_value=lambda: "offline-placeholder")
        ),
    )

    @contextmanager
    def tools(*args):
        yield None

    index = [] if state == "partial" else [{"id": "synthetic"}]
    monkeypatch.setattr(module, "corpus_dependencies", tools)
    monkeypatch.setattr(module, "execute_batch", lambda *args: index)
    monkeypatch.setattr(
        sys, "argv", ["benchmark_run.py", "execute-approved", "--dataset", str(dataset)]
    )
    if state == "complete":
        module.main()
    else:
        with pytest.raises(SystemExit) as error:
            module.main()
        assert error.value.code == 2
    assert json.loads((tmp_path / "records-index.json").read_text()) == index
