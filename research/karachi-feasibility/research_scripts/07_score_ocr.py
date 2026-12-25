"""Score OCR engines against samples/reference_annotations.json.
Header fields: does the exact reference value occur in OCR text after removing spaces/case? NOC line: parsed Adv number and day.
Tables: a cell is correct only if its exact digits appear; a row is correct only if area AND price appear on the same visual line (y within 6pt)."""
import json,re,pathlib,sys,collections
R=pathlib.Path(__file__).resolve().parent.parent; G=json.load(open(R/"samples/reference_annotations.json",encoding="utf8"))["docs"]
n=lambda s: re.sub(r"[^a-z0-9]","",s.lower())
num=lambda s: re.sub(r"[^0-9.]","",s).rstrip(".")
def load(e,d,p):
    f=R/f"samples/ocr/{e}/{d}_{p}.json"; return json.load(open(f,encoding="utf8")) if f.exists() else None
def lines(w):
    L=[]
    for x in sorted(w,key=lambda x:(x[1]+x[3])/2):
        c=(x[1]+x[3])/2
        if L and abs(L[-1][0]-c)<6: L[-1][1].append(x)
        else: L.append([c,[x]])
    return [" ".join(y[4] for y in sorted(l,key=lambda y:y[0])) for _,l in L]
res={}
for e in sys.argv[1:]:
    c=collections.Counter(); T=collections.Counter(); miss=[]; H=[]
    for d,g in G.items():
        o=load(e,d,g["page"])
        if not o: o={'text':'','words':[]}
        t=n(o["text"]); T["docs"]+=1
        for k in ("project","builder","licence","completion","plot","district","permit_date","plot_area"):
            if g.get(k):
                T[k]+=1
                if n(g[k]) in t: c[k]+=1
                else: miss.append(f"{d[6:26]}:{k}")
        L=lines(o["words"]); head=" ".join(L); 
        if g["adv_no"]:
            m=re.search(r"Adv\W{0,4}([^/]{0,9})/\s*20",head,re.I); T["adv_no(handwritten)"]+=1; H.append((g["adv_no"],m and m[1])); c["adv_no(handwritten)"]+= bool(m and re.sub(r"\s","",m[1])==g["adv_no"])
        T["issue_date(handwritten day)"]+=1; m=re.search(r"Dated?\s*[:;]?\s*(.{6,14})",head); c["issue_date(handwritten day)"]+= n(g["date"]) in n(" ".join(L[:25]))
        if g["rows"]:
            o2=load(e,d,g.get("rows_page",g["page"])); 
            o2=o2 or {'words':[]}
            L=[num(l.replace("O","0")) for l in lines(o2["words"])]; LL=lines(o2["words"]); blob=[re.sub(r"[^0-9.,]"," ",x) for x in LL]
            for q,a,p in g["rows"]:
                T["cell_area"]+=1; T["cell_price"]+=1; T["row(area+price same line)"]+=1
                fa=[i for i,b in enumerate(blob) if a in b.split() or a in [z.strip(".,") for z in b.split()]]
                fp=[i for i,b in enumerate(blob) if any(re.sub(r"[.,]","",re.split(r"[.](?=[0]{1,2}$)",z.strip("."))[0])==p.replace(",","") for z in b.split())]
                c["cell_area"]+=bool(fa); c["cell_price"]+=bool(fp); c["row(area+price same line)"]+=bool(set(fa)&set(fp))
    miss+=["ADV "+str(x) for x in H]; res[e]={k:f"{c[k]}/{T[k]}" for k in T if k!="docs"}|{"docs":T["docs"],"missed":miss}
(R/"samples/ocr_scores.json").write_text(json.dumps(res,indent=1))
for e,r in res.items(): print(e); [print("   ",k,v) for k,v in r.items()]
