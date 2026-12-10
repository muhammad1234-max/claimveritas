# Reproducing the measured evaluation without inference

The case archives contain actual hosted results, sanitized receipts and original
claim retrieval probes. Keep the frozen source/model data and normal development
PostgreSQL available using the existing README/setup instructions.

From the repository root, choose new output directories:

    .\backend\.venv\Scripts\python.exe scripts/evaluate.py score --dataset evaluation/frozen-ai-exploratory-v1.json --records evaluation/results/admission-v3/rescore-index.json --output artifacts/my-readonly-rescore
    .\backend\.venv\Scripts\python.exe scripts/render_evaluation.py --dataset evaluation/frozen-ai-exploratory-v1.json --scores artifacts/my-readonly-rescore --output artifacts/my-readonly-charts

These commands recheck quotations against the pinned source and issue no provider
requests. A new output path prevents accidental replacement of measured artifacts.
Compare metrics, usage, source hashes and records_sha256. A later checkout can have
a different current commit label while reproducing the same records and measures.
This exact read-only rescore passed after the authorized run.

The evaluated checkpoint was 0dc0fa6, with application implementation 9a4b310.
Frozen benchmark checksum is
2f702fc238a068539d5d65eab9419b53e93d876be24b2f15c4eec4e8c4789c53.
All prior pilot/recovery results remain separate. These consumed allocations
must never be used to repeat provider execution.
