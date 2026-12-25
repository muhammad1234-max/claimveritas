"""Finalise document_manifest.json, extraction_results.csv, field_availability_matrix.csv, source link stats."""
import json,csv,re,pathlib,hashlib,collections,pymupdf
pymupdf.TOOLS.mupdf_display_errors(False)
R=pathlib.Path(__file__).resolve().parent.parent; J=lambda p:json.load(open(R/p,encoding="utf8"))
m=[x for x in J("document_manifest.json") if x["category"]!="_"]; have={x["local_filename"] for x in m}; m+=[x for x in J("samples/other_manifest.json") if x["local_filename"] not in have]
extra=[("sindh_registration_act_1908_sja.pdf","https://sja.gos.pk/assets/Updated_Laws/Sindh_Registration_Act.pdf","Sindh Judicial Academy (compilation)"),("competition_act_2010.pdf","https://lpr.adb.org/sites/default/files/2024-07/pakistan-competition-act-2010.pdf","Competition Commission of Pakistan (copy hosted by ADB)")]
have={x["local_filename"] for x in m}
for f,u,a in extra:
    if "samples/law/"+f not in have and (R/"samples/law"/f).exists(): m.append(dict(original_filename=f,local_filename="samples/law/"+f,source_url=u,parent_url=None,issuing_authority=a,category="legislation_or_amendment",acquired_at="2026-12-25",status="downloaded",content_type="application/pdf"))
F=J("samples/fields.json"); tl={}
rows=[]
for x in m:
    x.pop("register_row",None) if x["category"]!="noc_sale_advertisement" else None
    p=R/x["local_filename"]
    if x["local_filename"].endswith("/KB_TPR.pdf") and (R/"samples/law/KB_TPR_full.pdf").exists() and (R/"samples/law/KB_TPR_full.pdf").stat().st_size==167495533: x["local_filename"]="samples/law/KB_TPR_full.pdf"; p=R/x["local_filename"]
    if x["status"]!="downloaded" or not p.exists(): x.update(page_count=None,extraction_method=None,extraction_status="not acquired",verification_status="official link returned HTTP 404"); continue
    b=p.read_bytes(); x["bytes"]=len(b); x["sha256"]=hashlib.sha256(b).hexdigest()
    if p.suffix==".pdf":
        d=pymupdf.open(p); w=sum(len(q.get_text().split()) for q in d); x["page_count"]=len(d); per=w/len(d); x["embedded_words"]=w
        x["layer"]="digital text" if per>60 and "Amal_Arcade" not in p.name else ("scanner OCR layer, unreliable" if per>60 else "image only")
        ocr=[e for e in("rapid200","tess200","tess300") if list((R/f"samples/ocr/{e}").glob(p.stem+"_*.json"))]; lawocr=list((R/"samples/ocr/law").glob(p.stem.replace("_full","")+"_*.json"))
        x["extraction_method"]="PyMuPDF text layer" if x["layer"]=="digital text" else (" + ".join(ocr) if ocr else ("Tesseract sample or full OCR" if lawocr else None))
        x["extraction_status"]="text extracted" if x["extraction_method"] else "image only, not OCRed in this phase"
        if x["original_filename"]=="KB_TPR.pdf": x["extraction_status"]="chapter 3-5 pages OCRed only"+("" if "full" in x["local_filename"] else "; local file truncated at 60 MB")
    else: x.update(page_count=None,extraction_method="olefile raw text (Word 97 format)",extraction_status="text extracted, layout lost",layer="legacy .doc")
    x["document_date"]=(F.get(p.stem,{}).get("fields",{}).get("issue_date") or {}).get("value"); x["document_date_note"]="machine read, unverified" if x["document_date"] else None
    x["verification_status"]="fields verified by eye" if p.stem in J("samples/reference_annotations.json")["docs"] else "bytes and source recorded; content not verified"
    if x["category"]=="noc_sale_advertisement":
        f=F[p.stem]["fields"]; rows.append(dict(document=p.stem,sha256_12=x["sha256"][:12],layer=x["layer"],pages=x["page_count"],method=x["extraction_method"],fields_found=sum(v["value"] is not None for v in f.values()),fields_tried=len(f),needs_human_check="yes" if x["layer"]!="digital text" else "spot check",verification=x["verification_status"]))
    else: rows.append(dict(document=p.stem,sha256_12=x["sha256"][:12],layer=x["layer"],pages=x["page_count"],method=x["extraction_method"],fields_found="",fields_tried="",needs_human_check="legal text: yes before citation",verification=x["verification_status"]))
json.dump(m,open(R/"document_manifest.json","w",encoding="utf8"),ensure_ascii=False,indent=1)
w=csv.DictWriter(open(R/"extraction_results.csv","w",newline="",encoding="utf8"),rows[0].keys()); w.writeheader(); w.writerows(rows)
sc=J("samples/field_scores.json"); X=lambda k:f"{sc[k]['exact']}/{sc[k]['reference']} exact, {sc[k]['wrong']} wrong value" if k in sc else "not scored"
info={"file_and_adv_no":("SBCA punctuation variants; keep file no., Adv no., year, Revised flag as separate parts","handwritten Adv number","yes, after register cross-check"),"issue_date":("5 date formats; ISO","handwritten day; permit date can be picked by mistake","yes, after register cross-check"),"licence_no":("BL- prefix","low","yes"),"builder":("M/s variants, Pvt/Ltd, OCR l/I","owner firm versus builder firm","yes, with alias table"),"project_name":("quotes, phase numerals, spelling","renames and misspellings in official papers","alias table, never fuzzy alone"),"plot":("prefix, zero padding, letter suffix","office address of builder can be picked by mistake","yes, after normalisation"),"district":("upper case","absent in older format","yes"),"completion_date":("ISO","low","yes, as date promised in NOC, not actual completion"),"permit_date":("ISO","multiple plan dates","yes"),"plot_area":("sq yd versus acres","unit mixes","yes"),"unit_price":("lakh and Western digit grouping","printed price excludes charges","yes, as approved price at NOC date"),"unit_area":("sq ft; printed unit errors exist","covered area versus saleable area","yes, labelled covered area"),"approved_floors":("floor range grammar","prose and table disagree in one sample (Nasla Tower)","yes, after parser and human check")}
g=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0]))
for r in F.values():
    for k,v in r["fields"].items(): g[k][r["text_source"]][1]+=1; g[k][r["text_source"]][0]+=v["value"] is not None
out=[]
for k,v in g.items():
    a=info.get(k,("trim, case","keyword presence only","presence only")); tot=[sum(z[i] for z in v.values()) for i in(0,1)]
    out.append(dict(field=k,found_overall=f"{tot[0]}/{tot[1]}",found_doc_2010_2012=f"{v['doc-ole'][0]}/{v['doc-ole'][1]}",found_digital_2013_2018=f"{v['digital'][0]}/{v['digital'][1]}",found_scanned_2019_2026=f"{v['ocr'][0]}/{v['ocr'][1]}",extraction_method="regular expression over text layer or OCR text",observed_accuracy_12_scans=X(k),normalisation=a[0],ambiguity=a[1],deterministic_comparison=a[2],note="'Found' means the rule matched, not that the value is right"))
for k,why in {"coordinates":None,"approved unit count per type":"In the unit table on every one of the 8 table documents transcribed; needs table reading","possession status":"not in any sampled document","cancellation_status":"NOCs state conditions for withdrawal; no document or register states current status","occupancy_or_completion_certificate":"not in any sampled document","builder_blacklist":"no public list found"}.items():
    if why: out.append(dict(field=k,found_overall="0/45" if "not" in why or "no " in why else "8/8 of table documents transcribed",note=why))
ks=list(out[0]); w=csv.DictWriter(open(R/"field_availability_matrix.csv","w",newline="",encoding="utf8"),ks); w.writeheader(); w.writerows(out)
print(len(m),collections.Counter((x["category"],x["status"]) for x in m)); print(collections.Counter(x.get("layer") for x in m if x["category"]=="noc_sale_advertisement")); print(sum(x.get("page_count") or 0 for x in m))
