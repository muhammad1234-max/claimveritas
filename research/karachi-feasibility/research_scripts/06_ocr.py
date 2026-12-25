"""OCR scanned NOCs. engine=tess200|tess300|rapid200. Saves samples/ocr/<engine>/<doc>_<page>.json {text, s, words:[x0,y0,x1,y1,text]}.
Usage: 06_ocr.py engine shard nshards [maxpages]"""
import sys, json, time, pathlib, pymupdf
R=pathlib.Path(__file__).resolve().parent.parent; eng,sh,ns=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); mp=int(sys.argv[4]) if len(sys.argv)>4 else 2
O=R/"samples/ocr"/eng; O.mkdir(parents=True,exist_ok=True)
tl={r["file"]:r for r in json.load(open(R/"samples/text_layer.json"))}
fs=[f for f,r in sorted(tl.items()) if "/noc/" in f and sum(r["words_per_page"])<20]+["samples/noc/Year-2026__Amal_Arcade.pdf"]
if eng.startswith("rapid"):
    from rapidocr import RapidOCR; import numpy as np; E=RapidOCR()
dpi=int(eng[-3:])
for f in fs[sh::ns]:
    d=pymupdf.open(R/f)
    for i,p in enumerate(d):
        if i>=mp: break
        out=O/f"{pathlib.Path(f).stem}_{i+1}.json"
        if out.exists(): continue
        t=time.perf_counter()
        if eng.startswith("tess"):
            pm=p.get_pixmap(dpi=dpi); q=pymupdf.open("pdf",pm.pdfocr_tobytes(language="eng",tessdata=str(R/"samples/tessdata"))); w=[[*map(lambda v:round(v,1),x[:4]),x[4]] for x in q[0].get_text("words")]; text=q[0].get_text()
        else:
            pm=p.get_pixmap(dpi=dpi); a=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,pm.n)[:,:,:3][:,:,::-1]; r=E(a)
            w=[[*(float(round(v*72/dpi,1)) for v in (b[:,0].min(),b[:,1].min(),b[:,0].max(),b[:,1].max())),t_,round(float(s),3)] for b,t_,s in zip(r.boxes,r.txts,r.scores)] if r.boxes is not None else []; text="\n".join(x[4] for x in w)
        out.write_text(json.dumps(dict(file=f,page=i+1,engine=eng,s=round(time.perf_counter()-t,2),text=text,words=w),ensure_ascii=False),encoding="utf8")
print(eng,sh,"done",flush=True)
