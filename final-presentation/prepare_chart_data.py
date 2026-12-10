"""Add human-readable provenance and Arial styles to the editable chart workbook.

Only the staged presentation package is rewritten. Chart values/ranges and all
repository benchmark artifacts remain unchanged.
"""
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from openpyxl import load_workbook
from openpyxl.styles import Font

root = Path(__file__).resolve().parent.parent
candidate = root / "tmp/final-presentation-build/candidate.pptx"
with ZipFile(candidate) as package:
    entries = {n: package.read(n) for n in package.namelist()}
workbooks = [n for n in entries if "/embeddings/" in n and n.endswith(".xlsx")]
assert len(workbooks) == 1
workbook = load_workbook(BytesIO(entries[workbooks[0]]))
sheet = workbook.active
assert [sheet.cell(r, 2).value for r in range(2, 5)] == [1, 9, 20]
sheet["A1"] = "Benchmark version"
sheet["A6"] = "Source: ClaimVeritas archived benchmark summaries"
sheet["A7"] = "evaluation/results/exploratory-v1-partial/summary.json"
sheet["A8"] = "evaluation/results/recovery-v2/summary.json"
sheet["A9"] = "evaluation/results/admission-v3/summary.json"
sheet["A11"] = "Units: completed verdicts / 20 scheduled cases, separately per version"
sheet["A12"] = "These are separate cohorts, not pooled evaluation results."
for row in sheet:
    for cell in row:
        if cell.value is not None:
            cell.font = Font(name="Arial", size=11, bold=cell.row == 1)
sheet.column_dimensions["A"].width = 72
sheet.column_dimensions["B"].width = 26
buffer = BytesIO()
workbook.save(buffer)
entries[workbooks[0]] = buffer.getvalue()
with ZipFile(candidate, "w", compression=ZIP_DEFLATED) as package:
    for name, content in entries.items():
        package.writestr(name, content)
print("Prepared editable chart workbook with unchanged counts and source notes.")
