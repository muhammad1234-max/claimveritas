"""Non-SBCA official documents (sindhlaws, SJA, CCP, AGP). Appends to other_manifest.json; merged later."""
import json, pathlib, time, urllib.request, urllib.parse, hashlib, datetime, re
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).resolve().parent.parent
S="https://www.sindhlaws.gov.pk/GazetteDownload.aspx?PubID="
D=[("sbco_1979_consolidated_sja.pdf","https://sja.gos.pk/assets/Acts_Ordinances_Rules/Sind%20Building%20Control%20Ordinance,%201979%20(Amendments%20upto%20date).pdf","Sindh Judicial Academy","legislation"),
("sbc_amendment_act_2014.pdf",S+"PUB-14-000237","Government of Sindh (Law Dept)","amendment"),
("sbc_amendment_act_2013.pdf",S+"PUB-14-000226","Government of Sindh (Law Dept)","amendment"),
("sindh_consumer_protection_act_gazette.pdf",S+"PUB-15-000081","Government of Sindh (Law Dept)","legislation"),
("sindh_consumer_protection_act_sja.pdf","https://sja.gos.pk/assets/Updated_Laws/Sindh%20Consumer%20Protection%20Act,%202014.pdf","Sindh Judicial Academy","legislation"),
("sindh_epa_2014.pdf",S+"PUB-14-000230","Government of Sindh (Law Dept)","legislation"),
("kda_revival_2016.pdf",S+"PUB-16-000022","Government of Sindh (Law Dept)","legislation"),
("mda_revival_2013.pdf",S+"PUB-14-000224","Government of Sindh (Law Dept)","legislation"),
("lda_revival_2013.pdf",S+"PUB-14-000223","Government of Sindh (Law Dept)","legislation"),
("registration_amendment_2026.pdf",S+"PUB-26-000009","Government of Sindh (Law Dept)","amendment"),
("sindh_local_gov_amendment_2026.pdf",S+"PUB-26-000074","Government of Sindh (Law Dept)","amendment"),
("ccp_deceptive_marketing_guidelines.pdf","https://cc.gov.pk/assets/images/guidlines/deceptive_marketing_guidelines_03_april%202023.pdf","Competition Commission of Pakistan","guidance"),
("agp_sbca_performance_audit_2020_21.pdf","https://agp.gov.pk/SiteImage/Policy/Performance%20Audit%20on%20Sindh%20Building%20Control%20Authority,%20its%20role%20in%20checking%20unauthorized%20constructions%20and%20dangerous%20buildings%20in%20Karachi%20-%20Audit%20Year%202020-21.pdf","Auditor General of Pakistan","audit_report"),
("shc_smpa_judgment.pdf","https://caselaw.shc.gov.pk/caselaw/view-file/MzA1Mjk5Y2Ztcy1kYzgz","Sindh High Court","court_decision")]
def go(d):
    n,u,a,c=d; e=dict(original_filename=n,local_filename="samples/law/"+n,source_url=u,parent_url=None,issuing_authority=a,category=c,acquired_at=datetime.datetime.now(datetime.UTC).isoformat())
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0 (research)"}),timeout=70) as r: raw=r.read(60_000_000); ct=r.headers.get("Content-Type"); lm=r.headers.get("Last-Modified"); fu=r.url
        (R/e["local_filename"]).write_bytes(raw); e|=dict(status="downloaded" if raw[:4]==b"%PDF" else "not_pdf",bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),content_type=ct,last_modified=lm,magic=raw[:4].hex(),final_url=fu)
    except Exception as x: e|=dict(status="failed",error=repr(x)[:160])
    print(e["status"],e.get("bytes"),n,e.get("error",""),flush=True); return e
def host(h): return [ (go(d), time.sleep(.5))[0] for d in D if urllib.parse.urlparse(d[1]).netloc==h ]
hs=sorted({urllib.parse.urlparse(d[1]).netloc for d in D})
with ThreadPoolExecutor(len(hs)) as ex: out=sum(ex.map(host,hs),[])
(R/"samples/other_manifest.json").write_text(json.dumps(out,indent=1))
