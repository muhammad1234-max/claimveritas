"""Insert link check results into the reports."""
import json,collections,pathlib
R=pathlib.Path(__file__).resolve().parent.parent; D=json.load(open(R/"samples/link_check.json")); c=collections.Counter(str(v["status"]) for v in D.values()); bad=[(v["page"],k,v["status"]) for k,v in D.items() if v["status"]!=200]
for b in bad: print(b)
t=f"All {len(D)} unique register links were requested once (headers only) on 2026-12-25: {c['200']} answered, {c['404']} returned HTTP 404"+(f" and {len(bad)-c['404']} failed for other reasons" if len(bad)!=c['404'] else "")+"."
for f in("04_GOVERNMENT_DATA_SOURCES.md","SUPERVISOR_REPORT.md"):
    p=R/f; s=p.read_text(encoding="utf8"); p.write_text(s.replace("LINKSTATS",t),encoding="utf8")
print(t)
