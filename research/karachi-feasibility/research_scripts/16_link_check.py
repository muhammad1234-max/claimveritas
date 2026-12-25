"""HEAD every unique register link once, sequentially, 0.4 s apart, with a plain research user agent. Resumable. -> samples/link_check.json"""
import json,time,pathlib,urllib.request,urllib.parse,urllib.error
R=pathlib.Path(__file__).resolve().parent.parent; F=R/"samples/link_check.json"; D=json.load(open(F)) if F.exists() else {}
L=sorted({(r["page"],l) for r in json.load(open(R/"samples/register_rows.json",encoding="utf8")) if r["page"][0] in "yh" and r["page"][1:].isdigit() for l in r["links"]})
for n,(p,l) in enumerate(L):
    if l in D: continue
    u=l if l.startswith("http") else "https://www.sbca.gos.pk/"+l.lstrip("/"); u=urllib.parse.quote(urllib.parse.unquote(u),safe=":/?=&%")
    try:
        with urllib.request.urlopen(urllib.request.Request(u,method="HEAD",headers={"User-Agent":"Mozilla/5.0 (compatible; research-linkcheck)"}),timeout=25) as r: D[l]=dict(page=p,status=r.status,type=r.headers.get("Content-Type"),bytes=int(r.headers.get("Content-Length") or 0),modified=r.headers.get("Last-Modified"))
    except urllib.error.HTTPError as e: D[l]=dict(page=p,status=e.code)
    except Exception as e: D[l]=dict(page=p,status="error",error=repr(e)[:80])
    if n%25==0: F.write_text(json.dumps(D,indent=0))
    time.sleep(.4)
F.write_text(json.dumps(D,indent=0)); print(len(L),"links done")
