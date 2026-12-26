"""Hashes, manifests and sealed files. Everything fails closed: a difference stops the stage."""

import hashlib
import json
import os
import stat
from datetime import UTC, datetime
from pathlib import Path


class IntegrityError(RuntimeError):
    """A file, a setting or an order of stages is not what was frozen."""


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(value: str) -> str:
    return sha256_bytes(value.encode("utf-8"))


def sha256_json(value) -> str:
    return sha256_text(json.dumps(value, sort_keys=True, ensure_ascii=False))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        while block := handle.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


def tree(root: Path, patterns: list[str]) -> dict[str, str]:
    """The hash of every file that the patterns name, by path below the root."""
    found = {}
    for pattern in patterns:
        for path in sorted(Path(root).glob(pattern)):
            if path.is_file() and "__pycache__" not in path.parts:
                found[path.relative_to(root).as_posix()] = sha256_file(path)
    if not found:
        raise IntegrityError(f"No file matches {patterns}")
    return dict(sorted(found.items()))


def differences(expected: dict, actual: dict, at: str = "") -> list[str]:
    """Paths of all values that differ. Values are never shown."""
    if isinstance(expected, dict) and isinstance(actual, dict):
        found = []
        for key in sorted(expected.keys() | actual.keys(), key=str):
            name = f"{at}/{key}"
            if key not in expected:
                found.append(f"{name}: added")
            elif key not in actual:
                found.append(f"{name}: missing")
            else:
                found += differences(expected[key], actual[key], name)
        return found
    return [] if expected == actual else [f"{at or '/'}: changed"]


def check_same(expected: dict, actual: dict, what: str) -> None:
    if found := differences(expected, actual):
        raise IntegrityError(f"{what} changed: {'; '.join(found[:10])}")


def write_json(path: Path, value, *, seal: bool = False) -> str:
    """Write once. A sealed file is read-only and a second write is refused."""
    path = Path(path)
    if path.exists() and not os.access(path, os.W_OK):
        raise IntegrityError(f"{path.name} is sealed")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if seal:
        read_only(path)
    return sha256_file(path)


def read_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_lines(path: Path, rows, *, seal: bool = False) -> str:
    path = Path(path)
    if path.exists() and not os.access(path, os.W_OK):
        raise IntegrityError(f"{path.name} is sealed")
    path.parent.mkdir(parents=True, exist_ok=True)
    body = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    path.write_bytes(body.encode("utf-8"))
    if seal:
        read_only(path)
    return sha256_file(path)


def read_lines(path: Path) -> list[dict]:
    text = Path(path).read_bytes().decode("utf-8")
    return [json.loads(line) for line in text.split("\n") if line.strip()]


def read_only(path: Path) -> None:
    Path(path).chmod(stat.S_IREAD)


def check_file(path: Path, expected: str) -> None:
    if not Path(path).exists():
        raise IntegrityError(f"{Path(path).name} is missing")
    if sha256_file(path) != expected:
        raise IntegrityError(f"{Path(path).name} was changed after it was sealed")
