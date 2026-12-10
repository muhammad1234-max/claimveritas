"""Source identity and byte integrity checks, including explicit online preparation."""

import hashlib
import json
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit

H = "{http://www.w3.org/1999/xhtml}"
PARSER_VERSION = "oj-xhtml-1.0.0"
DOCUMENT_VERSION = "EU_2024_1689_OJ_2024_07_12_EN"
MAX_BYTES = 5_000_000


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def parse_xml(raw: bytes) -> ET.Element:
    if len(raw) > MAX_BYTES or b"<!ENTITY" in raw.upper():
        raise ValueError("Oversized source or entity declarations are not permitted.")
    return ET.fromstring(raw)  # No external DTD/network resolution in ElementTree.


def validate_identity(raw: bytes) -> ET.Element:
    root = parse_xml(raw)
    title = root.find(f"{H}head/{H}title")
    if root.tag != H + "html" or title is None or title.text != "L_202401689EN.000101.fmx.xml":
        raise ValueError("Expected the original English OJ L_202401689 XHTML publication.")
    articles = [
        e.get("id")
        for e in root.iter()
        if e.get("id", "").startswith("art_") and e.get("id", "")[4:].isdigit()
    ]
    annexes = [e.get("id") for e in root.iter() if e.get("id", "").startswith("anx_")]
    if articles != [f"art_{n}" for n in range(1, 114)] or len(annexes) != 13:
        raise ValueError("Unexpected original-edition article/annex inventory.")
    return root


def load_manifest(path: Path) -> dict:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if manifest["document_version"] != DOCUMENT_VERSION:
        raise ValueError("Unsupported corpus edition.")
    if manifest["parser_version"] != PARSER_VERSION:
        raise ValueError("Parser version differs from the pinned manifest.")
    return manifest


def load_source(data_dir: Path, manifest: dict, *, fetch_missing: bool = False) -> bytes:
    path = (data_dir / manifest["raw_path"]).resolve()
    if not path.is_relative_to(data_dir.resolve()):
        raise ValueError("Source path escapes data directory.")
    if path.exists():
        raw = path.read_bytes()
    elif fetch_missing:
        url = manifest["acquisition"]["requested_url"]
        if urlsplit(url).scheme != "https" or urlsplit(url).hostname not in {
            "publications.europa.eu",
            "op.europa.eu",
            "eur-lex.europa.eu",
        }:
            raise ValueError("Only official HTTPS source URLs are permitted.")
        request = urllib.request.Request(url, headers={"Accept": "application/xhtml+xml"})
        with urllib.request.urlopen(request, timeout=30) as response:
            if response.status != 200 or urlsplit(response.url).hostname not in {
                "publications.europa.eu",
                "op.europa.eu",
                "eur-lex.europa.eu",
            }:
                raise ValueError("Unexpected download status or redirect host.")
            raw = response.read(MAX_BYTES + 1)
        # Validate before any cache write; no silent edition/byte replacement.
        validate_source(raw, manifest)
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(".download")
        temp.write_bytes(raw)
        temp.replace(path)
    else:
        raise FileNotFoundError("Pinned source missing; restore from Git or use --fetch-missing.")
    validate_source(raw, manifest)
    return raw


def validate_source(raw: bytes, manifest: dict) -> None:
    if len(raw) != manifest["acquisition"]["bytes"] or sha256(raw) != manifest["raw_sha256"]:
        raise ValueError("Source checksum/size mismatch; do not silently re-pin the corpus.")
    validate_identity(raw)
