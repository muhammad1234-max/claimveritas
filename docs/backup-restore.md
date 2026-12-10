# Private database backup and restoration

Existing ignored backup: `artifacts/presentation-backup/postgres-20261202.dump`.
SHA-256: `2fa454904b81b9ec761d2bd54a55af30febfc9aaef8b0b074e0799f8f087b73f`.
Keep it private: it includes user-submitted text, experiment results and reviews.
It is not a substitute for the separate ignored authorization/accounting journals.
The authentic public demo export remains under `docs/presentation-assets/`.

On 3 December, `scripts/check_backup_restore.py` restored this actual dump using
`pg_restore --exit-on-error --no-owner --no-privileges` in a **new**, uniquely named
PostgreSQL/pgvector container. Networking was disabled, no host ports or persistent
volumes were attached, and PGDATA used tmpfs. The seven restored frozen table and four historical table
full-row fingerprints matched the development baseline and migration was
`0004_workflow_runs`. It contained 599 runs, 556 atomic results, 710 evidence spans
and 53 review decisions. The disposable container was stopped/removed without `-v`.
The development database and existing volume were never a restore target.

Reproduce only with Docker running and the pinned image already cached:

```powershell
.\backend\.venv\Scripts\python.exe scripts/check_backup_restore.py
```

The script checks the known backup checksum, creates only its own fresh isolated
container and compares against `artifacts/final-mvp-before.json`. It refuses a
different backup. For another machine, establish an independently checked expected
source/history inventory before adapting the test; do not pretend a missing local
baseline has been verified.

For actual recovery, first preserve current data and journals. Restore into a new
empty database/Compose project, verify migration, corpus hashes, G4 quotations,
accepted run UUID and reviewer history, then separately approve switching the app
connection. Never restore over the current development database or remove its
volume as a troubleshooting shortcut. `--no-owner/--no-privileges` is appropriate
to the separate local test; production role/security changes are outside this MVP.

Safe stop/start of the normal demo is `docker compose stop`, then
`docker compose up -d --no-build --pull never`. It keeps the original named volume.
Missing accepted history is an explicit viewer error: use labelled real backup
assets until recovery, never fabricate a run or reuse a consumed API allocation.


## New completed-web-run backup (3 December 2026)

`artifacts/final-mvp-web-smoke/postgres-after-smoke.dump` includes the new normal-web
OpenAI run. Read-only pg_dump exited zero; archive signature checked, 2,268,967
bytes, SHA-256 `da05a49c9b18741189dbb0a8384dd738fe8574171b2765f666bd46e4917a2bb3`.
The original tested presentation backup remains untouched. This new archive has
**not** been restored; do not describe the earlier isolated restore test as a test
of this newer dump. Keep both private. The established safe restoration procedure
above applies only to a new isolated database, never the existing persistent volume.


## Stopped-benchmark backup — 5 December 2026

New private archive `artifacts/g8-exploratory-v1/postgres-after-stopped-benchmark.dump`
preserves both actual new runs. Read-only pg_dump exited zero; PGDMP header valid;
2,270,927 bytes; SHA-256
`620740250dc4893788d451d371cfc367feeef14a858a192dcec841bb826b039f`.
It remains ignored/private and was NOT restored/tested. All earlier backups and
their distinct restoration evidence remain unchanged. Never restore over current data.

## Recovery benchmark archive

The private post-recovery archive is `artifacts/g8-recovery-v2/postgres-after-recovery.dump` (2,336,287 bytes). SHA-256 is `052b116ccdaa391d686a6cdeab2ff0dc29cc4c7f13c71669dfa4ff9cc630627f`. Read-only archive listing verified the run, atomic result, evidence and review table data. Restoration of this archive remains untested. Keep the private journals alongside a separately secured copy.

## Completed admission-v3 benchmark archive

Private archive artifacts/g8-admission-v3/postgres-after-benchmark.dump is 2442705 bytes, SHA-256 6a8633fda8cb04f416b5fe91cccf6b241d5bc3456ada5f8ebcc1165970624d87. A read-only archive listing verified run, atomic-result, evidence and review table data. This new archive has not been restored. The earlier isolated restoration test applies to its original archive. Keep this dump and the private scoped journals secure. Restore into a separate empty environment.
