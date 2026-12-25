"""Table experiment: remove ruling lines with OpenCV morphology, then Tesseract at 300 dpi on the table crop only. -> samples/ocr/tess300nl"""
import cv2,numpy as np,pymupdf,json,pathlib,time,sys
R=pathlib.Path(__file__).resolve().parent.parent; O=R/"samples/ocr/tess300nl"; O.mkdir(exist_ok=True,parents=True)
G=json.load(open(R/"samples/reference_annotations.json",encoding="utf8"))["docs"]; sh,ns=int(sys.argv[1]),int(sys.argv[2]); dpi=300
todo=[(d,g.get("rows_page",g["page"])) for d,g in G.items() if g["rows"]]
for d,pn in todo[sh::ns]:
    t0=time.perf_counter(); p=pymupdf.open(R/f"samples/noc/{d}.pdf")[pn-1]; pm=p.get_pixmap(dpi=dpi,colorspace="gray"); a=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w).copy()
    b=cv2.adaptiveThreshold(a,255,cv2.ADAPTIVE_THRESH_MEAN_C,cv2.THRESH_BINARY_INV,41,15)
    h=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((1,120),np.uint8)); v=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((60,1),np.uint8))
    grid=cv2.dilate(h|v,np.ones((5,5),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(cv2.dilate(h|v,np.ones((9,9),np.uint8)))
    ok=(st[1:,2]>0.35*pm.w)&(st[1:,3]>120)&(st[1:,3]<0.7*pm.h); k=1+int(np.argmax(st[1:,2]*st[1:,3]*ok)); x,y,w,hh=st[k][:4]
    clean=a.copy(); clean[grid>0]=255; crop=clean[y:y+hh,x:x+w]; crop=cv2.copyMakeBorder(crop,40,40,40,40,cv2.BORDER_CONSTANT,value=255)
    crop=np.ascontiguousarray(crop); q=pymupdf.Pixmap(pymupdf.csRGB,pymupdf.Pixmap(pymupdf.csGRAY,crop.shape[1],crop.shape[0],crop.tobytes(),False)); q.set_dpi(dpi,dpi)
    z=pymupdf.open("pdf",q.pdfocr_tobytes(language="eng",tessdata=str(R/"samples/tessdata")))
    s=z[0].rect.width/crop.shape[1]; W=[[*[round(v/s*72/dpi,1) for v in t[:4]],t[4]] for t in z[0].get_text("words")]
    json.dump(dict(file=d,page=pn,s=round(time.perf_counter()-t0,2),text=z[0].get_text(),words=W,crop=[int(x),int(y),int(w),int(hh)]),open(O/f"{d}_{pn}.json","w",encoding="utf8"),ensure_ascii=False); print(d,pn,round(time.perf_counter()-t0,1),w,hh,flush=True)
