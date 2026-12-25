"""Clean text for searching. The original text is always kept and is what gets quoted."""

import hashlib
import re
import unicodedata
from collections import Counter

from .extraction import PAGE_BREAK, PRINTED_PAGE

URDU = re.compile(r"[\u0600-\u06ff]")
LATIN = re.compile(r"[A-Za-z]")


def fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def join_pages(pages: list[dict]) -> str:
    return PAGE_BREAK.join(page["text"] for page in pages)


def language(text: str) -> str:
    urdu, latin = len(URDU.findall(text)), len(LATIN.findall(text))
    if urdu > latin:
        return "ur"
    return "mixed" if urdu > 0.05 * latin and urdu > 20 else "en"


def running_lines(pages: list[dict]) -> set[str]:
    """Titles repeated at the top or bottom of many pages. They are not part of the law."""
    seen = Counter()
    for page in pages:
        lines = [re.sub(r"\d+", "#", x.strip()) for x in page["text"].splitlines() if x.strip()]
        seen.update(set(lines[:4] + lines[-2:]))
    needed = max(3, len(pages) * 0.4)
    return {line for line, count in seen.items() if count >= needed and len(line) < 140}


def normalize(text: str, furniture: set[str] = frozenset()) -> str:
    kept = []
    for line in re.split(r"[\n\f]", unicodedata.normalize("NFC", text)):
        line = line.strip()
        if not line or PRINTED_PAGE.match(line) or re.sub(r"\d+", "#", line) in furniture:
            continue
        kept.append(line)
    return re.sub(r"\s+", " ", " ".join(kept)).strip()
