"""Parse saved SBCA register pages into samples/register_rows.json and per-year counts (stdlib only)."""
import re, json, html, pathlib, collections, urllib.parse
from html.parser import HTMLParser
R = pathlib.Path(__file__).resolve().parent.parent
H = R / "samples" / "html"

class T(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True); s.rows=[]; s.row=None; s.cell=None; s.tab=0; s.head=[]; s.inh=False
    def handle_starttag(s, t, a):
        a = dict(a)
        if t=="table": s.tab+=1
        if t=="tr": s.row={"table":s.tab,"cells":[],"links":[]}; s.rows.append(s.row)
        if t in("td","th") and s.row is not None: s.cell=[]; s.row["cells"].append(s.cell)
        if t=="a" and s.row is not None and s.cell is not None and a.get("href"): s.row["links"].append(a["href"])
        if t in("h1","h2","h3","h4","h5"): s.inh=True; s.head.append("")
    def handle_endtag(s,t):
        if t in("td","th"): s.cell=None
        if t=="tr": s.row=None
        if t in("h1","h2","h3","h4","h5"): s.inh=False
    def handle_data(s,d):
        if s.cell is not None: s.cell.append(d)
        if s.inh: s.head[-1]+=d

def parse(name):
    t=(H/f"{name}.html").read_bytes().decode("utf8","replace"); n=len(re.findall(r"<!--.*?-->",t,re.S))
    p=T(); p.feed(t)
    rows=[{"table":r["table"],"cells":[" ".join("".join(c).split()) for c in r["cells"]],"links":r["links"]} for r in p.rows]
    return rows,[" ".join(h.split()) for h in p.head],t
def main():
    out=[]; summ=[]
    for f in sorted(H.glob("*.html")):
        n=f.stem
        if not re.fullmatch(r"[yh]\d{4}|psp",n): continue
        rows,heads,_=parse(n)
        hdr=next((r["cells"] for r in rows if any("NAME" in c.upper() for c in r["cells"])),[])
        data=[r for r in rows if r["cells"] and r["cells"]!=hdr and sum(bool(c) for c in r["cells"])>=3]
        links=[urllib.parse.unquote(l) for r in data for l in r["links"]]
        for r in data:
            out.append({"page":n,"cells":r["cells"],"links":[urllib.parse.unquote(l) for l in r["links"]]})
        summ.append({"page":n,"rows":len(data),"links":len(links),"unique_links":len(set(links)),"rows_without_link":sum(not r["links"] for r in data),
            "col_counts":dict(collections.Counter(len(r["cells"]) for r in data)),"header":hdr,"heading":[h for h in heads if h][:3]})
    (R/"samples"/"register_rows.json").write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf8")
    for s in summ: print(json.dumps(s,ensure_ascii=False))
if __name__=="__main__": main()
