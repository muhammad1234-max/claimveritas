"""RapidOCR (PP-OCR ONNX models, CPU) on reference pages at 200 dpi, in the same JSON shape as 06_ocr.py. args: shard nshards"""
import sys,json,time,pathlib,pymupdf,numpy as np
from rapidocr import RapidOCR
R=pathlib.Path(__file__).resolve().parent.parent; O=R/"samples/ocr/rapid200"; O.mkdir(parents=True,exist_ok=True); sh,ns=map(int,sys.argv[1:3])
G=json.load(open(R/"samples/reference_annotations.json",encoding="utf8"))["docs"]; todo=sorted({(d,p) for d,g in G.items() for p in (g["page"],g.get("rows_page",g["page"]))})
if len(sys.argv)>3: todo=[(f.stem,1) for f in sorted((R/"samples/noc").glob("*.pdf")) if (R/f"samples/ocr/tess200/{f.stem}_1.json").exists()]
e=RapidOCR()
for d,p in todo[sh::ns]:
    f=O/f"{d}_{p}.json"
    if f.exists(): continue
    pm=pymupdf.open(R/f"samples/noc/{d}.pdf")[p-1].get_pixmap(dpi=200,colorspace="rgb"); a=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,3)[:,:,::-1].copy()
    t=time.perf_counter(); r=e(a); s=round(time.perf_counter()-t,2); k=72/200
    W=[[*[round(float(v)*k,1) for v in (b[:,0].min(),b[:,1].min(),b[:,0].max(),b[:,1].max())],x] for b,x in zip(r.boxes,r.txts)] if r.txts else []
    json.dump(dict(file=d,page=p,s=s,text="\n".join(w[4] for w in W),words=W),open(f,"w",encoding="utf8"),ensure_ascii=False); print(d,p,s,len(W),flush=True)
