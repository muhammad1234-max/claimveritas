"""Exact plot-key matching: every number-bearing token must agree, plus one shared area word. Reports pairs and what they look like."""
import json,re,pathlib,itertools,collections
R=pathlib.Path(__file__).resolve().parent.parent; B=[r for r in json.load(open(R/"samples/register_records.json",encoding="utf8")) if r["page"][0]=="y"]
STOP=set("PLOT NO NOS KARACHI BLOCK SECTOR SCHEME LTD UNION TOWN ROAD AREA SURVEY SHEET DEH THE AND QUARTERS QUARTER CHS KCHS SUB ROW ACRES SQ YDS".split())
def key(a):
    a=a.upper().replace("–","-"); a=re.sub(r"\b(PLOT|NO|NOS|SURVEY|SHEET)\b[\s.:#-]*"," ",a); a=re.sub(r"\b([A-Z]{1,5})\s*-\s*0*(\d)",r"\1\2",a); a=re.sub(r"\b0+(\d)",r"\1",a)
    a=re.sub(r"\b(\d+(?:/\d+)?)\s*-\s*([A-Z])\b",r"\1\2",a); t=re.findall(r"[A-Z0-9/]+",a); return frozenset(x for x in t if any(c.isdigit() for c in x)),{x for x in t if x.isalpha() and len(x)>3}-STOP
nn=lambda s:re.sub(r"[^A-Z0-9]","",s.upper()); g=collections.defaultdict(list)
for r in B:
    k,w=key(r["addr"]); r["w"]=w
    if len(k)>=2: g[k].append(r)
P=[(a,b) for v in g.values() for a,b in itertools.combinations(v,2) if a["w"]&b["w"]]
diff=[(a,b) for a,b in P if nn(a["name"])!=nn(b["name"])]; same=[(a,b) for a,b in P if nn(a["name"])==nn(b["name"])]
rev=sum("REVIS" in r["noc"].upper() for r in B)
res=dict(rows=len(B),keys_with_two_plus_number_tokens=sum(map(len,g.values())),pairs_same_plot=len(P),same_name=len(same),different_name=len(diff),rows_marked_revised=rev,examples=[[a["name"],a["builder"],a["page"],a["noc"][-34:],b["name"],b["builder"],b["page"],b["noc"][-34:],a["addr"][:70],b["addr"][:70]] for a,b in diff],same_examples=[[a["name"],a["page"],a["noc"][-34:],b["page"],b["noc"][-34:],a["addr"][:60]] for a,b in same])
json.dump(res,open(R/"samples/plot_key_matches.json","w",encoding="utf8"),ensure_ascii=False,indent=1); print({k:v for k,v in res.items() if not isinstance(v,list)})
for x in res["examples"]: print(x)
print("--same"); [print(x) for x in res["same_examples"]]
