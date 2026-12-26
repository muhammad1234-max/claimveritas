# How to repeat the audit

> The answer key was written by an AI and no lawyer has checked it. The evidence roles of this audit were made by an AI as well. All rates show agreement with the key and not legal correctness. Ranges are 95% intervals.

All steps read local files. No step can search, and a test checks that the audit does not import the search or the first scorer.

Run from the `backend` folder:

```
.venv/Scripts/python ../scripts/phase2c_audit.py score
.venv/Scripts/python ../scripts/phase2c_audit.py report
.venv/Scripts/python ../scripts/phase2c_audit.py verify
.venv/Scripts/python -m pytest tests/unit/test_phase2c_audit.py
```

- `score` stops if the locked roles or profiles have changed.
- `report` stops if a public file would hold a question id or eight words in a row of a question.
- `verify --database` also hashes the 14 corpus tables in the local container, in a session that cannot write.

The private folder `audit-2c1` holds the question matrix, the mapping tables, the review lists and one private page. It must stay outside Git.
