"""Field-level accuracy of 11_extract_fields.py against reference_annotations.json (n = 12 docs, all scanned)."""
import json,re,pathlib,collections
R=pathlib.Path(__file__).resolve().parent.parent; F=json.load(open(R/"samples/fields.json",encoding="utf8")); G=json.load(open(R/"samples/reference_annotations.json",encoding="utf8"))["docs"]
n=lambda s:re.sub(r"[^a-z0-9]","",(s or "").lower()); M={"project":"project_name","builder":"builder","licence":"licence_no","completion":"completion_date","plot":"plot","district":"district","permit_date":"permit_date","plot_area":"plot_area","date":"issue_date"}
c=collections.defaultdict(lambda:[0,0,0,0]); bad=[]
for d,g in G.items():
    for a,b in M.items():
        v=F[d]["fields"][b]["value"]; r=c[b]
        if g.get(a) is None: r[3]+= v is not None; continue
        ok=n(g[a]).rstrip("0") in n(v) if a=="plot_area" else (n(g[a]) in n(v))
        r[0]+=1; r[1]+=ok; r[2]+= (v is not None and not ok)
        if not ok: bad.append((d[5:25],b,g[a],v))
print("field, with reference, exact, wrong value, value given where none noted"); [print(k,v) for k,v in c.items()]; [print("  ",x) for x in bad]
json.dump({k:dict(reference=v[0],exact=v[1],wrong=v[2],missing=v[0]-v[1]-v[2]) for k,v in c.items()},open(R/"samples/field_scores.json","w"),indent=1)
