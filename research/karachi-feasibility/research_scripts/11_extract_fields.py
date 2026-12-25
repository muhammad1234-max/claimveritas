"""Rule-based field extraction over every sampled sale NOC. Text source: digital text layer when real, else tess200 OCR.
Output samples/fields.json: per doc/field {value, page, bbox, text_source} or {value:null, missing_reason}. National ID numbers and personal names are never written."""
import json,re,pathlib,pymupdf,olefile
pymupdf.TOOLS.mupdf_display_errors(False)
R=pathlib.Path(__file__).resolve().parent.parent
CN=re.compile(r"\d{5}\s*-?\s*\d{7}\s*-?\s*\d"); D=r"(\d{1,2}\s?[-./]\s?\d{1,2}\s?[-./]\s?20\s?\d{2})"
P={
"file_and_adv_no":r"(SBCA[^\n]{0,60}?A[dD][vVyY]\W{0,4}[^\n/]{0,9}/\s*20\d\d|(?:K|S)BCA/[^\n]{4,60}/20\d\d)",
"issue_date":r"Dated?\s*[:;.]*\s*"+D,
"licence_no":r"\(?\s*(BL\s*[-–.]?\s*\d{2,5})",
"builder":r"(M\s?/\s?[sS]\s?\.?\s*(?!\.?\s*ABAD)[A-Z][^\n(,]{3,70}?)(?=\s*(?:\n|\(|,|Builder\s?Lic|having|HAVING))",
"project_name":r"(?:NAMELY|KNOWN\s*AS|PROJECT|NAME|FROM[^\n]{0,40}TO)\s*[:\n ]*[“\"'‘”]+\s*([^”\"“]{3,60})[”\"“’']",
"plot":r"\bPLOTS?\s*(?:NOS?\s*[.:]*|#|BEARING)?[\s#:]*((?:[A-Z]{1,5}\s*[-/ ]\s*)?\d[^\n]{0,70}|[A-Z]{1,5}\s?-\s?[^\n]{2,70}|COM[^\n]{2,60})",
"district":r"DISTRICT[\s,:-]*\(?\s*(SOUTH|EAST|WEST|CENTRAL|MALIR|KORANGI|KEAMARI)",
"completion_date":r"COMPLETION\s*(?:DATE)?(?:\s*OF\s*PROJECT)?\s*[:;.\-]*\s*"+D,
"construction_permit_or_plan_ref":r"((?:Construction\s*Permit|Building\s*Plan|Concept\s*Plan|Lay-?out\s*Plan)[^\n]{0,20}(?:No|vide)[^\n]{5,90})",
"permit_date":r"(?:Permit|plan)[^“]{0,140}?dated?\s*[:;.]*\s*"+D,
"approved_floors":r"((?:Basement|Ground|B\+G)[^\n]{0,30}\+[^\n]{4,120})",
"plot_area":r"((?:\d{1,3},)?\d{2,6}(?:\.\d+)?)\s*(?:Sq\.?\s*Y(?:ar)?ds?)",
"unit_price":r"(?:Rs\.?\s*)((?:\d{1,3},)+\d{3})",
"unit_area":r"(\d{2,6}\.\d{1,3})\s*(?:Sq\.?\s*f|Sft)?",
"payment_schedule":r"(schedule\s+of\s+payment|payment\s+schedule|(?:on|at)\s+booking[^\n]{0,20}\d+\s*%)",
"insurance_condition":r"(All\s+Risk|insurance)",
"environment_condition":r"(SEPA|Environmental\s+Protection)",
"withdrawal_or_cancellation_condition":r"((?:NOC|certificate)[^.]{0,120}(?:withdrawn|cancel+ed))",
"agreement_condition":r"(Model\s+Agreement|agreement[^.]{0,60}allottee|allottee[^.]{0,60}agreement)",
"survey_no":r"(Survey\s*Nos?\.?\s*[\d,&/ ()A-Z-]{1,40})","deh":r"\b(Deh\s+[A-Z][a-z]+|DEH\s+[A-Z]+)","tappo":r"(Tapp?o\s+[A-Za-z]+)","scheme":r"(Scheme\s*[-–]?\s*(?:No\.?)?\s*\d{1,2})","block":r"(Block\s*[-–]?\s*[A-Z0-9IVX]{1,4}\b)","sector":r"(Sector\s*[-–]?\s*[A-Z0-9IVX/-]{1,6})","town":r"([A-Z][A-Za-z-]+\s+Town)\b","coordinates":r"(\d{2}\s?°\s?\d{1,2}\s?['′]|latitude|longitude)",
"basement":r"(Basement)","mezzanine":r"(Mezzanine)","parking":r"(Parking)","commercial_units":r"(Shops?|Show\s*rooms?|Offices?|Godowns?)\b","facilities":r"(Recreation|Community|Mosque|Masjid|Gym|Play\s*area)","covered_area":r"(Covered\s*Area)","price_per_sqft":r"(per\s*sq\.?\s*ft|per\s*sft|p\.?s\.?ft|/\s*sft|/\s*Sq\.?\s*ft)","extra_charges":r"(Documentation|Transfer\s*fee|Utilities|West\s*open|Corner|external\s+(?:service|development))","architect":r"(Architect)\b(?!:)","structural_engineer":r"((?:Structur\w*|Civil)\s+Engineer|Engineer\s+Lic)","validity_period":r"(valid\s+(?:for|upto|up\s*to|till)[^\n]{3,60})","extension":r"(extension\s+(?:in|of)\s+(?:time|date|completion)[^\n]{0,40})",
"revision_or_corrigendum":r"(corrigendum|re-?vised|change\s+of\s+name|in\s+continuation|supersession)",
}
def doctext(f):
    if f.suffix==".doc":
        o=olefile.OleFileIO(str(f)); w=o.openstream("WordDocument").read(); a=w.decode("cp1252","ignore"); a=re.sub(r"[^\x09\x0a\x0d\x20-\x7e]+","\n",a); return "doc-ole",[(a,None)]
    d=pymupdf.open(f); t=[p.get_text() for p in d]
    if sum(len(x.split()) for x in t)>250 and "Amal_Arcade" not in f.name: return "digital",[(x,p.get_text("words")) for x,p in zip(t,d)]
    out=[]
    for i in range(len(d)):
        j=R/f"samples/ocr/rapid200/{f.stem}_{i+1}.json"
        if not j.exists(): j=R/f"samples/ocr/tess200/{f.stem}_{i+1}.json"
        if j.exists(): o=json.load(open(j,encoding="utf8")); out.append((o["text"],o["words"]))
        else: out.append(("",[]))
    return "ocr",out
def bbox(val,words):
    if not words: return None
    toks=[t for t in re.split(r"\s+",val) if len(t)>2][:6]; W=[w[4] for w in words]
    for i in range(len(W)):
        if toks and toks[0]==W[i]:
            q=words[i:i+len(val.split())]; q=[z for z in q if abs(z[1]-q[0][1])<8]; return [round(min(z[0] for z in q),1),round(min(z[1] for z in q),1),round(max(z[2] for z in q),1),round(max(z[3] for z in q),1)]
    return None
if __name__=="__main__":
    out={}
    for f in sorted((R/"samples/noc").iterdir()):
        src,pages=doctext(f); r={"text_source":src,"pages":len(pages),"fields":{}}
        for k,p in P.items():
            r["fields"][k]={"value":None,"missing_reason":"pattern not found in "+src+" text"}
            for i,(t,w) in enumerate(pages):
                t=CN.sub("[ID WITHHELD]",t); t0=re.split(r"\n\s*(?:SUB|Ref)",t,maxsplit=1,flags=re.I)[0] if k=="issue_date" else t; m=re.search(p,t0,re.I if k not in("builder",) else 0)
                if m:
                    v=" ".join(m[1].split()); r["fields"][k]={"value":v,"page":i+1,"bbox":bbox(m[1],w)}
                    if k in("unit_price","unit_area"): r["fields"][k]["count"]=sum(len(re.findall(p,x,re.I)) for x,_ in pages)
                    break
        out[f.stem]=r
    (R/"samples/fields.json").write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf8")
    import collections
    for k in P:
        c=collections.defaultdict(lambda:[0,0])
        for r in out.values(): c[r["text_source"]][1]+=1; c[r["text_source"]][0]+= r["fields"][k]["value"] is not None
        print(k.ljust(38),dict(c))
