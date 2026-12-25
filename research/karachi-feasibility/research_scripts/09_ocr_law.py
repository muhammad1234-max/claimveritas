"""OCR image-only law PDFs to samples/ocr/law/<doc>.json {page:text}. args: shard nshards dpi files..."""
import sys,json,pathlib,pymupdf,time
pymupdf.TOOLS.mupdf_display_errors(False)
R=pathlib.Path(__file__).resolve().parent.parent; O=R/"samples/ocr/law"; O.mkdir(parents=True,exist_ok=True); sh,ns,dpi=map(int,sys.argv[1:4])
for f in sys.argv[4:]:
    d=pymupdf.open(R/"samples"/f); out={}; g=O/f"{pathlib.Path(f).stem}__{sh}of{ns}.json"
    if g.exists(): out=json.load(open(g,encoding="utf8"))
    for i in range(sh,len(d),ns):
        if str(i+1) in out: continue
        try: out[str(i+1)]=pymupdf.open("pdf",d[i].get_pixmap(dpi=dpi,colorspace="rgb").pdfocr_tobytes(language="eng",tessdata=str(R/"samples/tessdata")))[0].get_text()
        except Exception as e: out[str(i+1)]="ERR "+repr(e)[:80]
        if i%10<ns: g.write_text(json.dumps(out,ensure_ascii=False),encoding="utf8")
    g.write_text(json.dumps(out,ensure_ascii=False),encoding="utf8")
