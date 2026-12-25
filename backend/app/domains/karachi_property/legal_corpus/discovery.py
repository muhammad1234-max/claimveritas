"""Look for property laws on official index pages that the registry does not list yet.

This only reports titles and links. A person decides what enters the registry.
"""

import re
from urllib.parse import quote, urljoin

import httpx

from .acquisition import AGENT, fetch, now, verified_context
from .sources import check_url

INDEXES = {
    "Sindh laws, 2024 onwards": "https://www.sindhlaws.gov.pk/"
    "TenureLaws.aspx?From=2024-02-24&To=2029-02-23&Label=x",
    "Sindh laws, 2018 to 2024": "https://www.sindhlaws.gov.pk/"
    "TenureLaws.aspx?From=2018-08-13&To=2024-02-23&Label=x",
    "Sindh notifications": "https://www.sindhlaws.gov.pk/Notification.aspx",
    "SBCA laws": "https://www.sbca.gos.pk/By_Laws_Ordinance",
    "KDA laws": "https://kda.gos.pk/",
}
FILE = re.compile(r"\.(?:pdf|docx?)(?:$|[?#])|PubID=", re.I)
TOPIC = re.compile(
    r"\bland\b|\bleases?\b|\brent(?:ed|al)?\b|tenan|evict|\bbuilding|town.?plan|master.?plan|zoning|\bpropert|"
    r"\bstamp|registration act|registration \(|cooperative|co-operative|housing|abadi|encroach|"
    r"local government|cantonment|development authority|succession|inherit|\bgifts?\b|\bpartition|"
    r"consumer|condominium|heritage|environmental protection|real estate|bogus|land revenue|coloni",
    re.I,
)

NOISE = re.compile(r"assembly of sindh (?:to|will) meet|pleased to appoint|universit", re.I)


def links(html: bytes, base: str) -> dict[str, str]:
    """URL to title. The title is the text of the table row or list item around the link."""
    from bs4 import BeautifulSoup

    found = {}
    for anchor in BeautifulSoup(html, "lxml").find_all("a", href=True):
        if not FILE.search(anchor["href"]):
            continue
        around = anchor.find_parent(["tr", "li"]) or anchor
        title = re.sub(r"\s+", " ", around.get_text(" ")).strip()[:200]
        url = quote(urljoin(base, anchor["href"]), safe=":/?&=%#()+,;")
        found.setdefault(url, title or url.rsplit("/", 1)[-1])
    return found


def file_name(url: str) -> str:
    """The Sindh portal links one file in several ways, so compare by publication number."""
    match = re.search(r"PUB-[\w-]+", url, re.I)
    return (match.group(0) if match else url.rsplit("/", 1)[-1]).lower()


def discover(known_urls, previous: dict | None = None, client=None) -> dict:
    known = {file_name(url) for url in known_urls}
    before = {row["url"] for row in (previous or {}).get("not_in_registry", [])}
    report = {"checked_at": now(), "indexes": {}, "not_in_registry": []}
    client = client or httpx.Client(
        headers={"User-Agent": AGENT},
        timeout=httpx.Timeout(60, connect=20),
        follow_redirects=True,
        verify=verified_context(),
    )
    seen = set()
    with client:
        for name, url in INDEXES.items():
            check_url(url)
            try:
                status, _, raw = fetch(client, url)
                found = links(raw, url) if status == 200 else {}
                error = None if status == 200 else f"HTTP {status}"
            except (httpx.HTTPError, ValueError) as problem:
                found, error = {}, f"{type(problem).__name__}: {problem}"[:200]
            report["indexes"][name] = {"url": url, "links": len(found), "error": error}
            for link, title in sorted(found.items()):
                key = file_name(link)
                if key in known or key in seen or NOISE.search(title) or not TOPIC.search(title):
                    continue
                seen.add(key)
                report["not_in_registry"].append(
                    {"index": name, "title": title, "url": link, "new": link not in before}
                )
    return report
