"""Smoke real local HTTP servers against the synthetic fixture; no DB/model needed.

Run after npm run build. Processes are hidden on Windows and always stopped.
Ports 18000 and 13000 are reserved for this short-lived check.
"""

import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def wait_for(url: str, process: subprocess.Popen) -> bytes:
    deadline = time.monotonic() + 40
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("Server exited; inspect artifacts/smoke-*.log.")
        try:
            with urllib.request.urlopen(url, timeout=1) as response:
                return response.read()
        except (OSError, urllib.error.URLError):
            time.sleep(0.25)
    raise TimeoutError(f"Server did not become ready: {url}")


def main() -> None:
    node = shutil.which("node")
    if not node:
        raise SystemExit("Node.js is required.")
    artifacts = ROOT / "artifacts"
    artifacts.mkdir(exist_ok=True)
    environment = dict(
        os.environ,
        LIVE_LLM_ENABLED="false",
        LLM_MAX_CALLS="0",
        LLM_MAX_TOTAL_TOKENS="0",
        NEXT_TELEMETRY_DISABLED="1",
        FRONTEND_URL="http://127.0.0.1:13000",
    )
    commands = [
        (
            "backend",
            ROOT / "backend",
            [
                sys.executable,
                "-m",
                "uvicorn",
                "app.main:app",
                "--host",
                "127.0.0.1",
                "--port",
                "18000",
            ],
        ),
        (
            "frontend",
            ROOT / "frontend",
            [
                node,
                "node_modules/next/dist/bin/next",
                "start",
                "--hostname",
                "127.0.0.1",
                "--port",
                "13000",
            ],
        ),
    ]
    processes = []
    logs = []
    try:
        for name, cwd, command in commands:
            log = (artifacts / f"smoke-{name}.log").open("w", encoding="utf-8")
            logs.append(log)
            process = subprocess.Popen(
                command,
                cwd=cwd,
                env=environment,
                stdout=log,
                stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
            processes.append(process)
        health = json.loads(wait_for("http://127.0.0.1:18000/api/v1/health", processes[0]))
        if health != {"status": "ok", "stage": "G0"}:
            raise RuntimeError("Unexpected backend health response.")
        wait_for(environment["FRONTEND_URL"], processes[1])
        subprocess.run(
            [node, "scripts/frontend-smoke.mjs"],
            cwd=ROOT,
            env=environment,
            check=True,
            timeout=20,
        )
        print("Backend health HTTP smoke passed; DB and hosted model were not started.")
    finally:
        for process in reversed(processes):
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
        for log in logs:
            log.close()


if __name__ == "__main__":
    main()
