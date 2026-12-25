"""Digital text layer test: PyMuPDF vs pdfplumber vs pypdf on every sampled PDF. Writes samples/text_layer.json"""
import pathlib, json, time, sys, warnings, logging, concurrent.futures as cf
warnings.filterwarnings("ignore"); logging.disable(logging.CRITICAL)
R = pathlib.Path(__file__).resolve().parent.parent
def one(p):
    import pymupdf, pdfplumber, pypdf
    pymupdf.TOOLS.mupdf_display_errors(False); r=dict(file=p.relative_to(R).as_posix()); 
    try:
        t=time.perf_counter(); d=pymupdf.open(p); tx=[pg.get_text() for pg in d]; r|=dict(pages=len(d),mu_words=sum(len(x.split()) for x in tx),mu_s=round(time.perf_counter()-t,3),
            words_per_page=[len(x.split()) for x in tx][:12],images=sum(len(pg.get_images()) for pg in d),rot=sorted({pg.rotation for pg in d}),size=[round(d[0].rect.width),round(d[0].rect.height)],producer=d.metadata.get("producer"),creator=d.metadata.get("creator"),created=d.metadata.get("creationDate"),fonts=len({f[3] for pg in d for f in pg.get_fonts()}))
        n=min(len(d),12)
        t=time.perf_counter(); 
        with pdfplumber.open(p) as q: r|=dict(pl_words=sum(len((g.extract_text() or "").split()) for g in q.pages[:n]),pl_tables=sum(len(g.extract_tables()) for g in q.pages[:n]),pl_s=round(time.perf_counter()-t,3))
        t=time.perf_counter(); q=pypdf.PdfReader(p); r|=dict(py_words=sum(len((g.extract_text() or "").split()) for g in q.pages[:n]),py_s=round(time.perf_counter()-t,3))
    except Exception as e: r["error"]=repr(e)[:150]
    return r
if __name__=="__main__":
    fs=[p for s in ("noc","law","registers") for p in sorted((R/"samples"/s).glob("*.pdf"))]
    with cf.ProcessPoolExecutor(3) as ex: out=list(ex.map(one,fs))
    (R/"samples/text_layer.json").write_text(json.dumps(out,indent=1))
    for r in out: print(r["file"][8:60].ljust(52),r.get("pages"),"w",r.get("mu_words"),r.get("pl_words"),r.get("py_words"),"img",r.get("images"),"tab",r.get("pl_tables"),"s",r.get("mu_s"),r.get("pl_s"),r.get("py_s"),r.get("rot"),(r.get("producer") or "")[:22],r.get("error",""))
