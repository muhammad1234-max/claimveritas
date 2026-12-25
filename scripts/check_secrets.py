"""Content-free credential/generated-file check for intended project candidates."""

import json
import re
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from dotenv import dotenv_values  # noqa: E402
from sqlalchemy.engine import make_url  # noqa: E402
from sqlalchemy.exc import ArgumentError  # noqa: E402

EXAMPLES = {".env.example", ".env.hosted.example"}


def local_passwords():
    """Passwords in the ignored .env. They are compared with file contents, never printed."""
    found = set()
    for name, value in dotenv_values(ROOT / ".env").items():
        if name.endswith("DATABASE_URL") and value:
            try:
                found.add(make_url(value).password)
            except ArgumentError:
                continue
        elif name.endswith("PASSWORD"):
            found.add(value)
    # The example password is public. Any other one must stay out of the files.
    return [value.encode() for value in found - {None, "", "local-demo-only"}]


def check(*, staged=False):
    args = (
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"]
        if staged
        else ["git", "ls-files", "--cached", "--others", "--exclude-standard"]
    )
    paths = subprocess.check_output(args, cwd=ROOT, text=True).splitlines()
    keys = local_passwords()
    patterns = {
        "provider_key_signature": (
            rb"(?:gsk_[A-Za-z0-9]{40,}|sk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{40,})"
        ),
        "google_key_signature": rb"(?:AIza[A-Za-z0-9_-]{35}|\bAQ\.[A-Za-z0-9_-]{40,})",
        "private_key_header": rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
        "aws_access_key_signature": rb"AKIA[A-Z0-9]{16}",
    }
    failures = []
    count = 0
    for name in paths:
        if name.startswith("tmp/"):
            continue  # unrelated owner work is never staged by this sprint
        p = ROOT / name
        if (p.name.startswith(".env") and p.name not in EXAMPLES) or any(
            x in p.parts for x in (".cache", "node_modules", ".venv", ".next")
        ):
            failures.append(dict(path=name, category="generated_or_private_file"))
            continue
        if not p.is_file():
            continue
        raw = (
            subprocess.check_output(["git", "show", ":" + name], cwd=ROOT)
            if staged
            else p.read_bytes()
        )
        if len(raw) > 5000000:
            failures.append(dict(path=name, category="unnecessary_large_file"))
            continue
        if p.suffix == ".docx":
            import io

            with ZipFile(io.BytesIO(raw)) as archive:
                raw = b"\n".join(archive.read(n) for n in archive.namelist() if n.endswith(".xml"))
        for label, pattern in patterns.items():
            if re.search(pattern, raw):
                failures.append(dict(path=name, category=label))
        if any(k in raw for k in keys):
            failures.append(dict(path=name, category="matches_ignored_local_credential"))
        count += 1
    return dict(
        staged=staged,
        files_checked=count,
        matching_findings=failures,
        credential_values_disclosed=False,
        passed=not failures,
    )


if __name__ == "__main__":
    result = check(staged="--staged" in sys.argv)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
