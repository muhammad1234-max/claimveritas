# Reproduction guide

## Set up

```powershell
uv sync --project backend --frozen --extra dev --extra corpus
```

## Rebuild from stored files

No network is used. Finished OCR pages are kept, so a stopped run can go on.

```powershell
backend\.venv\Scripts\python -X utf8 scripts\legal_corpus.py build
```

## Single steps

| Command | Purpose | Network |
|---|---|---|
| discover | List property titles on official index pages that are not registered | Yes |
| acquire | Download registered documents that are missing. `--retry` tries failed ones again | Yes |
| extract | Read text and run OCR. `--no-ocr` skips OCR | No |
| parse | Split text into provisions | No |
| references | Find references and amendments | No |
| validate | Check structure and citations | No |
| coverage | Write reports and the dataset manifest | No |
| stats | Print the totals | No |
| check-updates | Compare official files with stored ones. It never replaces a file | Yes |

```mermaid
flowchart LR
  R[Source registry] --> L{"Host on the list?"}
  L -- no --> X[Refuse]
  L -- yes --> D[Download slowly, with retries]
  D --> H[SHA-256 and file type check]
  H --> S[(Raw store, not in Git)]
  H --> M[Acquisition manifest]
```

```mermaid
flowchart LR
  S[(Raw store)] --> T[Text layer]
  T -- poor or empty --> O[OCR on this computer]
  T --> P[Split into provisions]
  O --> P
  P --> A[References and amendments]
  A --> V[Validation and citations]
  V --> C[Coverage and dataset manifest]
```

```mermaid
flowchart LR
  A1[Amending Act] -- AMENDS --> M1[Main Act]
  A1 -- section 2 --> OP[Operation: substitutes section 9]
  OP --> T1[Target provision, if held]
  CP[Consolidated copy] -- footnote --> A1
  CP -- copy of --> M1
```

## Time and space

- Raw files, text and OCR results take about 450 MB. The public dataset takes about 16 MB.
- OCR reads about 6 to 8 pages a minute on this 8-thread computer. It is the slow step: allow about two and a half hours from nothing.
- All other steps together take about four minutes.
- No graphics card or paid service is needed.

## Without the raw files

The tests on a fresh clone still check the registries, public index, parser, citations and question bank. Tests that need full text are skipped. To get the files, run `acquire`. Official sites can change or remove files, so an exact copy is not guaranteed. The fingerprints will show any difference.

## Keeping it fresh

`check-updates` is run by hand. `validation/freshness.json` suggests how often to check each source. No scheduled job exists.
