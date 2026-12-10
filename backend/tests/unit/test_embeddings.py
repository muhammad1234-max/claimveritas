import copy
import json
import math

import pytest

from app.ingestion.embeddings import (
    FastEmbedCPU,
    cache_path,
    chunk_spans,
    digest,
    load_pin,
    normalized,
    prepare_cache,
    prepare_embeddings,
    profile_id,
    validate_cache,
    vector_literal,
    weighted_mean,
)
from app.ingestion.snapshot import load_snapshot
from app.ingestion.storage import insert_rows, source_records
from tests.g2_support import ROOT, FakeEncoder, WordTokenizer


def test_chunks_preserve_every_unicode_character_and_tail():
    raw = "  αβ\u00a0word\n" * 700 + "final.  "
    spans = chunk_spans(raw, WordTokenizer(), limit=100)
    assert len(spans) > 1
    assert "".join(raw[c["start"] : c["end"]] for c in spans) == raw
    for ordinal, span in enumerate(spans):
        assert span["ordinal"] == ordinal
        assert span["token_count"] <= 100
        assert span["raw_sha256"] == digest(raw[span["start"] : span["end"]].encode())
        assert span["start"] == (spans[ordinal - 1]["end"] if ordinal else 0)
    with pytest.raises(ValueError):
        chunk_spans("  ", WordTokenizer())
    with pytest.raises(ValueError):
        chunk_spans(raw, WordTokenizer(), limit=481)


@pytest.mark.parametrize("vector", [[0.0] * 384, [1.0] * 383, [math.nan] * 384, [math.inf] * 384])
def test_invalid_vectors_are_rejected(vector):
    with pytest.raises(ValueError):
        normalized(vector)
    with pytest.raises(ValueError):
        vector_literal(vector)


def test_aggregation_and_profile_are_deterministic():
    a, b = [0.0] * 384, [0.0] * 384
    a[0], b[1] = 1, 1
    mean = weighted_mean([{"embedding": a, "token_count": 3}, {"embedding": b, "token_count": 4}])
    assert mean[:2] == pytest.approx([0.6, 0.8])
    pin = load_pin(ROOT / "data/embedding_model.json")
    assert profile_id(pin) == profile_id(dict(reversed(list(pin.items()))))
    changed = dict(pin, revision="0" * 40)
    assert profile_id(changed) != profile_id(pin)


def test_cache_missing_tampered_and_unsafe_paths_fail_closed(tmp_path):
    pin = load_pin(ROOT / "data/embedding_model.json")
    with pytest.raises(FileNotFoundError):
        validate_cache(tmp_path, pin)
    with pytest.raises(FileNotFoundError):
        FastEmbedCPU(tmp_path, pin)
    folder = cache_path(tmp_path, pin)
    folder.mkdir()
    (folder / "config.json").write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="checksum"):
        validate_cache(tmp_path, pin)
    with pytest.raises(ValueError):
        cache_path(tmp_path, dict(pin, revision="../unsafe"))
    with pytest.raises(ValueError):
        prepare_cache(tmp_path, dict(pin, repository="unapproved/model"))
    fake = dict(pin, files={"../secret": {"bytes": 1, "sha256": "0" * 64}})
    with pytest.raises(ValueError):
        validate_cache(tmp_path, fake)


def test_explicit_preparation_checks_bytes_and_never_replaces_corruption(tmp_path, monkeypatch):
    import io

    raw = b"pinned model fixture"
    pin = dict(
        load_pin(ROOT / "data/embedding_model.json"),
        files={"fixture.onnx": {"bytes": len(raw), "sha256": digest(raw)}},
    )
    urls = []

    def fetch(url, timeout):
        urls.append(url)
        return io.BytesIO(raw)

    monkeypatch.setattr("urllib.request.urlopen", fetch)
    assert prepare_cache(tmp_path, pin)["files"] == 1
    assert pin["revision"] in urls[0]
    prepare_cache(tmp_path, pin)
    assert len(urls) == 1
    target = cache_path(tmp_path, pin) / "fixture.onnx"
    target.write_bytes(b"corrupt")
    with pytest.raises(ValueError):
        prepare_cache(tmp_path, pin)
    assert target.read_bytes() == b"corrupt"


def test_bad_download_is_not_installed(tmp_path, monkeypatch):
    import io

    pin = dict(
        load_pin(ROOT / "data/embedding_model.json"),
        files={"fixture.onnx": {"bytes": 3, "sha256": digest(b"abc")}},
    )
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **k: io.BytesIO(b"bad"))
    with pytest.raises(ValueError):
        prepare_cache(tmp_path, pin)
    assert not (cache_path(tmp_path, pin) / "fixture.onnx").exists()


def test_model_policy_cannot_silently_change(tmp_path):
    pin = load_pin(ROOT / "data/embedding_model.json")
    for key, value in [
        ("dimensions", 768),
        ("provider", "CUDAExecutionProvider"),
        ("max_chunk_tokens", 512),
        ("aggregation", "truncate"),
    ]:
        path = tmp_path / "pin.json"
        path.write_text(json.dumps(dict(pin, **{key: value})))
        with pytest.raises(ValueError):
            load_pin(path)


def test_frozen_snapshot_records_preserve_classification_and_provenance():
    snapshot = load_snapshot(ROOT / "data")
    records = source_records(snapshot)
    assert [len(records[t]) for t in records] == [1, 347, 124, 57]
    refs = records["section_references"]
    assert sum(r["classification"] == "verified" for r in refs) == 12
    assert sum(r["classification"] == "unreviewed" for r in refs) == 112
    assert all(
        not r["verified"] and "to_section_id" not in r for r in records["reference_diagnostics"]
    )
    for original, stored in zip(snapshot["sections"], records["sections"], strict=True):
        assert stored["raw_text"] == original["raw_text"]
        assert stored["id"] == original["id"]
        assert stored["source_locator"] == original["source_locator"]
    altered = copy.deepcopy(snapshot)
    altered["diagnostics"]["unresolved_references"][0]["verified"] = True
    with pytest.raises(ValueError):
        source_records(altered)


def test_embedding_bundle_preserves_source_hashes_and_deduplicates_encoding():
    raw = "same text " * 500
    sections = [
        {"id": str(i), "raw_text": raw, "raw_sha256": digest(raw.encode())} for i in range(2)
    ]
    bundle = prepare_embeddings(sections, FakeEncoder())
    assert len(bundle["sections"]) == 2
    assert len(bundle["chunks"]) == 6
    assert bundle["sections"][0]["embedding"] == bundle["sections"][1]["embedding"]
    assert all(r["source_sha256"] == digest(raw.encode()) for r in bundle["chunks"])


def test_storage_identifiers_are_not_interpolated_from_untrusted_input():
    with pytest.raises(ValueError):
        insert_rows(None, "documents; DROP TABLE sections", [{"id": "x"}])
    with pytest.raises(ValueError):
        insert_rows(None, "documents", [{"id); DROP TABLE sections": "x"}])
