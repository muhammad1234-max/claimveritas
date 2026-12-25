"""Download the documented sample sequentially (0.7s gap, 60 MB cap) and append document_manifest.json. Re-runnable: skips existing."""
import json, pathlib, time, urllib.request, urllib.parse, hashlib, datetime, re, sys
R = pathlib.Path(__file__).resolve().parent.parent
B = "https://www.sbca.gos.pk/"
rows = json.load(open(R/"samples/register_rows.json", encoding="utf8"))
PICK = {"y2010":[1],"y2011":[10],"y2012":[40],"y2013":[1,30],"y2014":[1,55],"y2015":[29,85],"y2016":[15,57],"y2017":[1,41],
 "y2018":[1,7],"y2019":[5,20],"y2020":[20,40],"y2021":[3,18],"y2022":[1,40],"y2023":[1,2],"y2024":[1,2,4,5,8],"y2025":[1,3,5],
 "y2026":[1,2,3,4,7,9,10,15,17,18],"h2021":[3],"h2024":[2],"h2026":[1]}
extra = [("naya8", next(r for r in rows if "Apartment-8" in str(r["links"]) and r["page"]=="y2020"))]
jobs = []
for p, idx in PICK.items():
    rr = [r for r in rows if r["page"]==p]
    for i in idx: jobs.append((p, rr[i-1]))
jobs += [("y2020", extra[0][1])]
LAW = ["pdf/KB_TPR.pdf","pdf/SINDH-GOVERNMENT-GAZETTE.pdf","pdf/RIB_TPR.pdf","pdf/Licensing-Enlistment-of-Professional.pdf","pdf/R-AM-13-Feb-2014.pdf",
 "pdf/R-AM-08-Apr-2024.pdf","pdf/R-AM-25-Sep-2023.pdf","pdf/13072023_The_Sindh_Govt_Gazette.pdf","pdf/R-AM-2002-2004.pdf"] + [f"pdf/R-AM-07-Aug-2025-0{i}.pdf" for i in range(1,10)]
REG = ["pdf/illegal_societies-31-10-2024.pdf","pdf/List_of_Dangerous_Buildings_30-09-2026.pdf","forms/Model Agreement.pdf","pdf/Notification_14-06-23.pdf"]
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0 (research)"}), timeout=60) as r:
        return r.read(60_000_000), r.headers.get("Content-Type"), r.headers.get("Last-Modified")
M = R/"document_manifest.json"
man = json.loads(M.read_text(encoding="utf8")) if M.exists() else []
have = {m["source_url"] for m in man if m["status"]=="downloaded"}
def fetch(cat, sub, path, parent, reg=None):
    url = B + urllib.parse.quote(path)
    if url in have: return
    name = path.rsplit("/",1)[-1]
    local = f"samples/{sub}/" + re.sub(r"[^A-Za-z0-9._-]+","_",(parent.rsplit("/",1)[-1][-9:]+"__" if sub=="noc" else "")+name)
    e = dict(original_filename=name, local_filename=local, source_url=url, parent_url=parent, acquired_at=datetime.datetime.now(datetime.UTC).isoformat(),
             issuing_authority="Sindh Building Control Authority", category=cat, register_row=reg)
    try:
        raw, ct, lm = get(url)
        (R/local).write_bytes(raw)
        e |= dict(status="downloaded", bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), content_type=ct, last_modified=lm, magic=raw[:4].hex())
    except Exception as x: e |= dict(status="failed", error=repr(x)[:160])
    man[:] = [m for m in man if m["source_url"]!=url] + [e]
    print(e["status"], e.get("bytes"), local, e.get("last_modified"), flush=True)
    M.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf8"); time.sleep(0.7)
which = sys.argv[1]
if which=="noc":
    for p, r in jobs:
        page = ("Year-" if p[0]=="y" else "housing-Year-")+p[1:]
        fetch("noc_sale_advertisement", "noc", r["links"][0], B+page, r["cells"])
else:
    for p in LAW: fetch("legislation_or_amendment","law",p,B+"By_Laws_Ordinance")
    for p in REG: fetch("register_or_form","registers",p,B)
