"""Audit the sealed Phase 2C results. This program cannot search and never writes an original file.

phase2c_audit.py score    score all locked profiles and write the private results
phase2c_audit.py report   write the private page, notes and the public documents
phase2c_audit.py verify   compare every original file with the state before the audit
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from phase2c_audit import files, integrity  # noqa: E402


def verify() -> int:
    before = files.load(files.AUDIT / "integrity_before.json")
    after = integrity.report(database="--database" in sys.argv)
    after["changed_since_the_audit_began"] = integrity.tampered(before["hashes"], after["hashes"])
    after["new_original_files"] = sorted(set(after["hashes"]) - set(before["hashes"]))
    files.write_json("integrity_after.json", after)
    bad = [k for k in ("changed_since_the_audit_began", "new_original_files",
                       "differences_from_manifests", "differences_from_earlier_seals",
                       "frozen_files_changed", "database_tables_changed")
           if after.get(k)]  # fmt: skip
    print(f"{after['files']} original files, {after['frozen_files']} frozen files. Problems: {bad}")
    return bool(bad)


def main() -> int:
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step == "verify":
        return verify()
    if step in ("score", "report"):
        from phase2c_audit.analysis import Analysis

        analysis = Analysis()
        analysis.run()
        if step == "report":
            from phase2c_audit import reporting

            reporting.write(analysis)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
