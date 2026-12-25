"""OCR a page range of a PDF. args: file start end shard nshards dpi"""
import sys,json,pathlib,pymupdf
pymupdf.TOOLS.mupdf_display_errors(False); R=pathlib.Path(__file__).resolve().parent.parent
f,a,b,s,n,dpi=sys.argv[1],*map(int,sys.argv[2:7]); d=pymupdf.open(R/f); o={}
for i in range(a-1+s,b,n):
    o[i+1]=pymupdf.open("pdf",d[i].get_pixmap(dpi=dpi,colorspace="rgb").pdfocr_tobytes(language="eng",tessdata=str(R/"samples/tessdata")))[0].get_text()
(R/f"samples/ocr/law/{pathlib.Path(f).stem}_{a}_{b}_{s}.json").write_text(json.dumps(o,ensure_ascii=False),encoding="utf8")
