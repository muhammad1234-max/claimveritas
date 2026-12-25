"""Render 07_CLAIM_VERIFICATION_MATRIX.md from the CSV."""
import csv,pathlib,itertools
R=pathlib.Path(__file__).resolve().parent.parent; rows=list(csv.DictReader(open(R/"claim_verification_matrix.csv",encoding="utf8")))
o=["# Claim verification matrix","","41 claim types. The CSV `claim_verification_matrix.csv` has every column, including evidence, extraction method, LLM, numeric and geographic needs. Reliability is a judgement from the sample, not a measured score.","","**Rule for all rows:** a missing public record is never proof that an approval does not exist.",""]
for g,it in itertools.groupby(rows,key=lambda r:r["group"]):
    o+=[f"## {g}","","| Id | Claim | Source | Law | How it is checked | Reliability | False-positive risk | Abstain when | MVP |","|---|---|---|---|---|---|---|---|---|"]
    o+=["| "+" | ".join([r["id"],f"**{r['claim_type']}.** \"{r['example']}\"",r["official_source"],r["legal_provision"],r["algorithm"],r["expected_reliability"],r["false_positive_risk"],r["abstain_when"],r["mvp_priority"]])+" |" for r in it]+[""]
o+="""## The twelve product questions

| Question | Class | Reason |
|---|---|---|
| Does the project have an official sale NOC? | Partial coverage | Listed NOCs are clear. The register has gaps, so "no" cannot be concluded |
| Does the developer name match? | Public data | Builder is in every register row and in most sampled NOCs. Brand names need aliases |
| Does the location match the registered plot? | Public data | Plot is in the register. Needs an exact plot key |
| How many floors are documented? | Partial coverage | Floor text was found in 35 of 45 files, and some papers contradict themselves |
| Are the apartment sizes supported? | Partial coverage | Unit tables exist, but recent files are scans |
| Are the unit counts consistent? | Partial coverage | Same as above, with a row-sum check |
| Is the supplied NOC consistent with the published copy? | User-provided documents | Needs the user's copy. Field comparison works, file hash rarely will |
| What conditions apply? | Partial coverage | Usually on the back page in small print |
| Which approvals are missing? | Partial coverage | We can list what is not in evidence. We cannot say it was never granted |
| Has a revised approval or notice been published? | Partial coverage | Revisions and 52 warning entries are public, but status after issue is not |
| Which legal provisions are relevant? | Public data | Core law is available. Needs proofreading and legal review |
| What should a buyer request? | Public data | Regulations and the SBCA model agreement support a checklist |

Questions that need partnerships: live NOC status, occupancy certificates and title. Technically difficult: Urdu and stylised advertisements. Unsupported: fraud, safety, title, litigation-free and return claims.

## Scope exclusions

Title verification, ownership certification, fraud findings, investment advice, valuation, litigation history guarantees, property outside Karachi, tenancy, inheritance and agricultural land. The product should name the exclusion and say who can help.

## Verdict and safety model

**Eight conclusions that must stay separate:** a document exists; it applies to this project; a claim matches it; it applied on a given date; it is still valid; the project complies with law; title is clear; the purchase is financially safe. This product can support the first four. It can only give dated evidence on the fifth. It must not conclude the last three.

**Primary verdicts (4):** `SUPPORTED`, `CONTRADICTED`, `PARTIALLY_SUPPORTED`, `INSUFFICIENT_EVIDENCE`. These match the four-value shape the current code already uses.

**Status flags beside the verdict:** `CONFLICTING_RECORDS`, `AMBIGUOUS_PROJECT_MATCH`, `OUTSIDE_JURISDICTION`, `OUTSIDE_CORPUS_COVERAGE`, `REQUIRES_MANUAL_REVIEW`, `CURRENT_STATUS_UNKNOWN`. Reason: a claim can be contradicted and also need review, so one list cannot hold both.

**Evidence order for one fact:** (1) official approval document and its later revision, (2) government register row, (3) official notice, (4) developer document, (5) marketing, (6) user statement. For a legal question: Act and amendments, then regulations, then court decisions that interpret them, then guidance. A later decision on appeal replaces the earlier one, and both stay visible. A register row does not beat a document it conflicts with. The conflict is shown.

**Wording rules**

| Never say | Say instead |
|---|---|
| "No NOC exists" | "We did not find an NOC in the SBCA public register, checked on this date. The register has known gaps" |
| "Fraud" or "illegal" | "The advertised size differs from the approved document" |
| "The NOC is valid" | "An NOC dated X exists. We have no public source for its current status" |
| "Safe to buy" | List what was checked, what was not, and what to request |

No investment or safety score.""".split("\n")
(R/"07_CLAIM_VERIFICATION_MATRIX.md").write_text("\n".join(o)+"\n",encoding="utf8")
