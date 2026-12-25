"""Fetch SBCA register pages politely (1 request at a time, 1s gap) and save raw HTML.
Usage: python 01_crawl_registers.py   -> ../samples/html/*.html"""
import time, urllib.request, urllib.parse, pathlib, json, datetime
OUT = pathlib.Path(__file__).resolve().parent.parent / "samples" / "html"
OUT.mkdir(parents=True, exist_ok=True)
B = "https://www.sbca.gos.pk/"
PAGES = {"home": "", "psp": "home/public_sale_projects", "bylaws": "By_Laws_Ordinance", "history": "History",
         "faq": "home/faq", "forms": "Forms", "timelines": "Timelines", "latest_news": "home/latest_news",
         "plans_overall": "home/Overall_building_plans_sbca", "approve_building_plan": "home/approve_building_plan",
         "licensed_professional": "home/licensed_professional", "swf_report": "home/swf_report", "scrm": "scrm",
         "rlco": "Rlco", "onewindow": "home/onewindowcell", "pm_package": "pm_package",
         "lessor_gov": "home/GetLessorStatus/Government", "lessor_private": "home/GetLessorStatus/Private",
         "lessor_coop": "home/GetLessorStatus/Cooperative",
         "prof_struct": "home/GetApprovedStatus/Structure Engineer", "prof_arch": "home/GetApprovedStatus/Architect"}
PAGES |= {f"y{y}": f"Year-{y}" for y in range(2010, 2027)}
PAGES |= {f"h{y}": f"housing-Year-{y}" for y in range(2021, 2027)}
log = []
for name, path in PAGES.items():
    url = B + urllib.parse.quote(path)
    f = OUT / f"{name}.html"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research)"}), timeout=45) as r:
            raw, st = r.read(), r.status
        f.write_bytes(raw)
    except Exception as e:
        raw, st = b"", repr(e)[:120]
    log.append({"name": name, "url": url, "status": st, "bytes": len(raw), "accessed": datetime.datetime.now(datetime.UTC).isoformat()})
    print(name, st, len(raw), flush=True)
    time.sleep(1)
(OUT / "_crawl_log.json").write_text(json.dumps(log, indent=1))
