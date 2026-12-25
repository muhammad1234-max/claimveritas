"""Entity-resolution experiment on the SBCA register rows. Deterministic keys first; RapidFuzz only proposes candidates, never merges."""
import json,re,pathlib,collections,itertools
from rapidfuzz import fuzz
R=pathlib.Path(__file__).resolve().parent.parent; rows=json.load(open(R/"samples/register_rows.json",encoding="utf8")); out={}
recs=[]
for i,r in enumerate(rows):
    c=[" ".join(x.split()) for x in r["cells"]]
    if len(c)<4 or not re.match(r"\d",c[0]): continue
    noc=next((x for x in c if re.search(r"(S|K)BCA",x,re.I)),""); b=next((x for x in c if re.match(r"\s*M\s*/?\s*\.?s\b|^M/S",x,re.I)),"")
    y=r["page"]; rest=[x for x in c[1:] if x not in(noc,b) and not re.fullmatch(r"[\d\s./-]+",x)]
    addr=next((x for x in rest if re.search(r"\b(plot|sector|block|scheme|deh|survey|karachi|quarters|society|road)\b|\d",x,re.I) and len(x)>18),""); names=[x for x in rest if x!=addr]
    recs.append(dict(i=i,page=y,noc=noc,builder=b or (names[0] if len(names)>1 else ""),name=names[-1] if names else "",addr=addr,date=next((x for x in c[1:] if re.fullmatch(r"[\d\s./-]{8,14}",x)),""),link=(r["links"] or [""])[0]))
nn=lambda s:re.sub(r"[^A-Z0-9]","",s.upper())
def nockey(s):
    m=re.search(r"ADV\W*(\d+)\s*/?\s*(\d{4})",s,re.I); f=re.search(r"/(\d{1,5})(?:/(?:RE-?)?REVISED)?/\s*(?:RE-?)?(?:REVISED\s*)?ADV",s,re.I); return (f[1] if f else None,m[1].lstrip("0"),m[2]) if m else None
nb=lambda s:re.sub(r"[^A-Z0-9 ]"," ",re.sub(r"\b(M\s*/?\s*\.?S\b\.?|MESSRS|BUILDERS?|DEVELOPERS?|DEVELOPMENTS?|ENTERPRISES?|ASSOCIATES?|PVT|PRIVATE|LTD|LIMITED|CO|COMPANY|AND)\b","",s.upper())).strip()
B=[r for r in recs if r["page"].startswith("y")]; H=[r for r in recs if r["page"].startswith("h")]
for lab,S in(("buildings",B),("housing",H)):
    k=collections.defaultdict(list); adv=collections.defaultdict(list)
    for r in S:
        q=nockey(r["noc"]); r["key"]=q
        if q: k[q].append(r); adv[q[1:]].append(r)
    dup={q:v for q,v in k.items() if len(v)>1 and q[0]}; adv2={q:v for q,v in adv.items() if len({x["key"] for x in v})>1}
    names=collections.Counter(nn(r["name"]) for r in S); bu={nn(r["builder"]) for r in S if r["builder"]}; bn={re.sub(" +"," ",nb(r["builder"])) for r in S if r["builder"]}
    out[lab]=dict(rows=len(S),rows_with_parsed_noc_key=sum(bool(r["key"]) for r in S),unique_noc_keys=len(k),same_full_noc_number_groups=len(dup),same_adv_and_year_but_different_file_no=len(adv2),unique_names_normalised=len(names),names_repeated=sum(v>1 for v in names.values()),unique_builders_punctuation_only=len(bu),unique_builders_suffix_stripped=len(bn),missing=dict(noc=sum(not r["noc"] for r in S),builder=sum(not r["builder"] for r in S),name=sum(not r["name"] for r in S),addr=sum(not r["addr"] for r in S),link=sum(not r["link"] for r in S)))
    out[lab]["dup_examples"]=[[(x["page"],x["name"],x["noc"][-34:],x["date"]) for x in v] for v in list(dup.values())[:14]]
    out[lab]["adv_reuse_examples"]=[[(x["page"],x["name"],x["noc"][-34:]) for x in v] for v in list(adv2.values())[:6]]
    out[lab]["repeat_name_examples"]=[[(x["page"],x["name"],x["addr"][:45],x["noc"][-30:]) for x in S if nn(x["name"])==q] for q,v in names.items() if v>1][:25]
# fuzzy candidates: similar names, compare plot token
plot=lambda a:set(re.findall(r"\b(?:[A-Z]{1,4}-?\s?\d+(?:/[A-Z0-9-]+)?|\d{2,5})\b",a.upper())); cand=[]
for a,b in itertools.combinations(B,2):
    if nn(a["name"])==nn(b["name"]): continue
    s=fuzz.token_sort_ratio(a["name"].upper(),b["name"].upper())
    if s>=85: cand.append((round(s),a["name"],b["name"],a["page"],b["page"],fuzz.token_set_ratio(nb(a["builder"]),nb(b["builder"]))>=90,len(plot(a["addr"])&plot(b["addr"])),round(fuzz.token_set_ratio(a["addr"].upper(),b["addr"].upper()))))
out["fuzzy_name_pairs_ge85"]=dict(n=len(cand),same_builder=sum(c[5] for c in cand),address_ge90=sum(c[7]>=90 for c in cand),both=sum(c[5] and c[7]>=90 for c in cand)); out["fuzzy_examples"]=sorted(cand,key=lambda c:-c[0])[:60]
same=[(a["name"],b["name"],a["page"],b["page"],a["addr"][:70],b["addr"][:70],a["builder"],b["builder"]) for a,b in itertools.combinations(B,2) if len(a["addr"])>25 and fuzz.token_sort_ratio(a["addr"].upper(),b["addr"].upper())>=96 and nn(a["name"])!=nn(b["name"])]
out["same_address_different_name"]=dict(n=len(same),examples=same[:40])
# cross-check against SBCA "no NOC granted" notices
W="The Greens|Mateen Complex|Karachi Dream Villas|Umm Ul Qura City|Al-Qasar Tower|Mustafa Cottages|Rehman Square|Detho Iconic Tower|DJ Residency|Al-Ghafoor Industrial Zone|Al-Ghafoor Overseas Block|Country Residences|Shangrila City|Rumaisa City|Rabia Apartment|Hameed Residencia|King's Comforts|Komal Arcade|Zubair Residency|Danish Park View-II|Centric Tower|Canal View City|Atap Town|Al-Ghafoor Green City Extension|Gulshan-e-Rabia Phase-II|RYS Residency|Gulzar Classic|Bilquis Trade Centre|Mehmad Tower|Ideal Gold Town|Ajmair|Shahryar Arcade|Graduates Homes|Raji City|Macca Tower Mall & Residency|Z.H.U China City|Phoenix Heights|M-6 Corner|Abdul Razzak Residency|Memon Comforts|Madina Cresent|Meraj One Luxury|Al-Mujeeb Garden|Kaneez Fatima Town|Al Hassan Arcade|Gulshan-e-Kaneez Fatima Town|Ayesha Town|Hills City".split("|")
out["notice_vs_register"]=[(w,round(s),r["name"],r["page"],r["addr"][:80],r["noc"][-28:],r["date"]) for w in W for r in B+H if (s:=fuzz.token_sort_ratio(w.upper(),r["name"].upper()))>=84]
out["notice_names"]=len(W); json.dump(recs,open(R/"samples/register_records.json","w",encoding="utf8"),ensure_ascii=False,indent=0); json.dump(out,open(R/"samples/entity_resolution.json","w",encoding="utf8"),ensure_ascii=False,indent=1)
for k in("buildings","housing"): print(k); [print("  ",a,b) if not isinstance(b,list) else [print("  ",a,x) for x in b[:12]] for a,b in out[k].items()]
print(out["fuzzy_name_pairs_ge85"]); [print("  ",x) for x in out["fuzzy_examples"][:26]]; print(out["same_address_different_name"]["n"]); [print("  ",x) for x in same[:22]]; print("NOTICE"); [print("  ",x) for x in out["notice_vs_register"]]
