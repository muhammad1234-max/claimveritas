"""Download the registered documents once, politely, and record exactly what arrived.

A stored file is never overwritten. If a source later serves different bytes, the new file is
kept beside the old one as a candidate and a change report is written for a person to review.
"""

import hashlib
import ssl
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import httpx

from .schemas import Source
from .sources import CorpusError, check_url, read_json

AGENT = "Mozilla/5.0 (compatible; legal-research-corpus/1.0)"
MAX_BYTES = 200_000_000
SIGNATURES = (
    (b"%PDF", "pdf"),
    (b"PK\x03\x04", "docx"),
    (b"\xff\xd8\xff", "jpg"),
    (b"\x89PNG", "png"),
)
RETRY_STATUS = {429, 500, 502, 503, 504}


def file_kind(raw: bytes) -> str:
    """Trust the first bytes, not the content type. Error pages often arrive with status 200."""
    head = raw[:1024].lstrip()
    for signature, kind in SIGNATURES:
        if head.startswith(signature):
            return kind
    if head[:200].lower().startswith((b"<!doctype html", b"<html")):
        # The Sindh High Court serves some judgments as pages exported from Microsoft Word.
        if b"schemas-microsoft-com" in head or b"Microsoft Word" in head:
            return "html"
        raise CorpusError("The server sent a web page instead of a document")
    raise CorpusError("The file type is not recognised")


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def verified_context() -> ssl.SSLContext:
    """Certificates are always checked. The system store also finds missing intermediates."""
    try:
        import truststore
    except ImportError:
        return ssl.create_default_context()
    return truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)


def stored_path(raw_dir: Path, entry: dict) -> Path:
    return raw_dir / "documents" / entry["file"]


def store(raw_dir: Path, source_id: str, raw: bytes) -> dict:
    kind, digest = file_kind(raw), sha256(raw)
    name = f"{source_id}.{digest[:12]}.{kind}"
    path = raw_dir / "documents" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        temporary = path.with_suffix(".part")
        temporary.write_bytes(raw)
        temporary.replace(path)
    return {"file": name, "kind": kind, "sha256": digest, "bytes": len(raw)}


def fetch(client: httpx.Client, url: str, headers=None, tries: int = 3, pause=time.sleep):
    """Return (status, headers, bytes). Refusals such as 403 are final and are not retried."""
    for attempt in range(tries):
        try:
            with client.stream("GET", url, headers=headers or {}) as response:
                check_url(str(response.url))
                if response.status_code in RETRY_STATUS and attempt + 1 < tries:
                    pause(2**attempt * 2)
                    continue
                body, size = [], 0
                for chunk in response.iter_bytes():
                    size += len(chunk)
                    if size > MAX_BYTES:
                        raise CorpusError("The file is larger than the limit")
                    body.append(chunk)
                return response.status_code, response.headers, b"".join(body)
        except httpx.TransportError:
            if attempt + 1 == tries:
                raise
            pause(2**attempt * 2)
    raise AssertionError("unreachable")


def _one(client, source: Source, raw_dir: Path, previous: dict | None) -> dict:
    entry = {"id": source.id, "url": source.url, "checked_at": now()}
    headers = {}
    if previous and previous.get("etag"):
        headers["If-None-Match"] = previous["etag"]
    elif previous and previous.get("last_modified"):
        headers["If-Modified-Since"] = previous["last_modified"]
    try:
        status, received, raw = fetch(client, source.url, headers)
        if status == 304 and previous:
            return previous | {"checked_at": entry["checked_at"], "outcome": "UNCHANGED"}
        if status != 200:
            return entry | {"outcome": "FAILED", "error": f"HTTP {status}"}
        return (
            entry
            | store(raw_dir, source.id, raw)
            | {
                "outcome": "ACQUIRED",
                "retrieved_at": entry["checked_at"],
                "content_type": received.get("content-type"),
                "last_modified": received.get("last-modified"),
                "etag": received.get("etag"),
            }
        )
    except (httpx.HTTPError, CorpusError) as error:
        return entry | {"outcome": "FAILED", "error": f"{type(error).__name__}: {error}"[:200]}


def _run(sources, raw_dir, previous, save, *, per_host=2, delay=0.4, seconds=None):
    """Work through each host with a small fixed number of connections."""
    hosts = defaultdict(list)
    for source in sources:
        hosts[check_url(source.url)].append(source)
    results, lock, started = {}, threading.Lock(), time.monotonic()
    context = verified_context()

    def work(queue):
        with httpx.Client(
            headers={"User-Agent": AGENT},
            timeout=httpx.Timeout(60, connect=20),
            follow_redirects=True,
            verify=context,
        ) as client:
            for source in queue:
                if seconds and time.monotonic() - started > seconds:
                    return
                entry = _one(client, source, raw_dir, previous.get(source.id))
                with lock:
                    results[source.id] = entry
                    save(entry)
                time.sleep(delay)

    queues = [items[n::per_host] for items in hosts.values() for n in range(per_host)]
    queues = [queue for queue in queues if queue]
    with ThreadPoolExecutor(len(queues) or 1) as pool:
        list(pool.map(work, queues))
    return results


def acquire(sources, raw_dir: Path, manifest: dict, save, *, retry=False, seconds=None) -> dict:
    """Fetch what is missing. Failed documents are left alone unless `retry` is set."""
    wanted = []
    for source in sources:
        entry = manifest.get(source.id)
        if entry and entry.get("file") and stored_path(raw_dir, entry).exists():
            continue
        if entry and entry["outcome"] == "FAILED" and not retry:
            continue
        wanted.append(source)
    return _run(wanted, raw_dir, {}, save, seconds=seconds)


def check_updates(sources, raw_dir: Path, manifest: dict, seconds=None) -> dict:
    """Compare the live files with the stored ones. The approved manifest is not changed."""
    known = [s for s in sources if manifest.get(s.id, {}).get("file")]
    live = _run(known, raw_dir / "candidates", manifest, lambda entry: None, seconds=seconds)
    report = {"checked_at": now(), "unchanged": [], "changed": [], "broken": [], "not_checked": []}
    for source in known:
        entry = live.get(source.id)
        if entry is None:
            report["not_checked"].append(source.id)
        elif entry["outcome"] == "FAILED":
            report["broken"].append({"id": source.id, "error": entry["error"]})
        elif entry["sha256"] == manifest[source.id]["sha256"]:
            report["unchanged"].append(source.id)
        else:
            report["changed"].append(
                {
                    "id": source.id,
                    "instrument_id": source.instrument_id,
                    "approved_sha256": manifest[source.id]["sha256"],
                    "live_sha256": entry["sha256"],
                    "candidate_file": entry["file"],
                }
            )
    return report


def seed(sources, raw_dir: Path, manifest: dict, legacy: list[dict], legacy_root: Path, save):
    """Reuse files from earlier research when the URL and the recorded fingerprint both match."""
    by_url = {row["source_url"]: row for row in legacy if row.get("sha256")}
    for source in sources:
        row = by_url.get(source.url)
        if not row or manifest.get(source.id, {}).get("file"):
            continue
        path = legacy_root / row["local_filename"]
        if not path.exists():
            continue
        raw = path.read_bytes()
        if sha256(raw) != row["sha256"]:
            continue
        save(
            {"id": source.id, "url": source.url, "checked_at": row["acquired_at"]}
            | store(raw_dir, source.id, raw)
            | {
                "outcome": "ACQUIRED",
                "retrieved_at": row["acquired_at"],
                "content_type": row.get("content_type"),
                "last_modified": row.get("last_modified"),
                "etag": None,
                "reused_from": "phase-0-research",
            }
        )


def duplicates(manifest: dict) -> dict[str, list[str]]:
    groups = defaultdict(list)
    for entry in manifest.values():
        if entry.get("sha256"):
            groups[entry["sha256"]].append(entry["id"])
    return {digest: sorted(ids) for digest, ids in sorted(groups.items()) if len(ids) > 1}


def load_manifest(path: Path) -> dict:
    return {row["id"]: row for row in read_json(path, {"documents": []})["documents"]}
