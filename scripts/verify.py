"""Run the installed offline checks; invoke with backend's Python."""

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
npm = shutil.which("npm.cmd") or shutil.which("npm")
if not npm:
    raise SystemExit("Install Node.js 24 and npm first.")

checks = [
    (ROOT, [sys.executable, "scripts/check_secrets.py"]),
    (ROOT / "backend", [sys.executable, "-m", "ruff", "check", ".", "../scripts"]),
    (
        ROOT / "backend",
        [sys.executable, "-m", "ruff", "format", "--check", ".", "../scripts"],
    ),
    (ROOT / "backend", [sys.executable, "-m", "pytest"]),
    (ROOT, [sys.executable, "scripts/export_contract.py", "--check"]),
    (ROOT, [sys.executable, "scripts/zoning_db.py", "validate"]),
    (ROOT / "frontend", [npm, "run", "lint"]),
    (ROOT / "frontend", [npm, "run", "typecheck"]),
    (ROOT, ["node", "scripts/test-zoning.mjs"]),
]
for cwd, command in checks:
    print(f"Running: {' '.join(command)}", flush=True)
    subprocess.run(command, cwd=cwd, check=True)
print("All offline checks passed.")
