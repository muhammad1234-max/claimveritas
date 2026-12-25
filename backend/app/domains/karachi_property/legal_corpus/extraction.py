"""Read page text from stored documents, and say honestly how each page was read.

Methods: `native` is a real text layer. `embedded_ocr` is a text layer that somebody else's
scanner software added over a page image, so it can contain mistakes. `ocr` was read here.
"""

import math
import re
import statistics
from pathlib import Path

PAGE_BREAK = "\f\n"
RENDER_DPI = 200
MIN_CHARACTERS = 80
LOW_CONFIDENCE = 0.85

# A wrong character in one of these can change the law, so they are listed for human checking.
SENSITIVE = re.compile(
    r"\b(?:shall|may|must|not|unless|except|provided)\b|\d+(?:[.,/-]\d+)*\s*%?|\b[IVXLC]{2,}\b",
    re.I,
)
WORD = re.compile(r"[A-Za-z]{4,}")
PRINTED_PAGE = re.compile(
    r"^\s*(?:page\s*)?[-\u2013(\[]?\s*(\d{1,4})\s*[-\u2013)\]]?(?:\s*(?:of|/)\s*\d+)?\s*$", re.I
)


def sensitive_fields(text: str) -> list[str]:
    return [match.group(0).strip() for match in SENSITIVE.finditer(text)]


def needs_ocr(text: str) -> bool:
    return len(re.sub(r"\s", "", text)) < MIN_CHARACTERS


def known_word_share(text: str, vocabulary: set[str]) -> float | None:
    """Share of longer words that also appear in clean text elsewhere in the corpus."""
    words = [word.lower() for word in WORD.findall(text)]
    if len(words) < 20:
        return None
    return sum(word in vocabulary for word in words) / len(words)


def printed_page(text: str) -> str | None:
    """A lone number on the first or last line. Anything less clear is left unknown."""
    lines = [line for line in text.splitlines() if line.strip()]
    for line in lines[:1] + lines[-1:]:
        if match := PRINTED_PAGE.match(line):
            return match.group(1)
    return None


def group_lines(boxes: list[dict]) -> list[list[dict]]:
    """Put OCR boxes into reading order: rows from top to bottom, then left to right."""
    if not boxes:
        return []
    height = statistics.median(box["y1"] - box["y0"] for box in boxes) or 1
    rows: list[list[dict]] = []
    for box in sorted(boxes, key=lambda b: (b["y0"] + b["y1"]) / 2):
        middle = (box["y0"] + box["y1"]) / 2
        if rows:
            last = statistics.mean((b["y0"] + b["y1"]) / 2 for b in rows[-1])
            if middle - last < height * 0.5:
                rows[-1].append(box)
                continue
        rows.append([box])
    return [sorted(row, key=lambda b: b["x0"]) for row in rows]


def pdf_pages(path: Path) -> list[dict]:
    import pypdfium2 as pdfium
    import pypdfium2.raw as raw

    pages = []
    with pdfium.PdfDocument(path) as document:
        for number, page in enumerate(document, 1):
            text = page.get_textpage().get_text_bounded().replace("\r\n", "\n").replace("\r", "\n")
            text = text.replace("\f", "\n").replace("\ufffe", "-").replace("\x00", "")
            area, largest = page.get_width() * page.get_height(), 0.0
            for item in page.get_objects(filter=(raw.FPDF_PAGEOBJ_IMAGE,), max_depth=3):
                left, bottom, right, top = item.get_bounds()
                largest = max(largest, (right - left) * (top - bottom) / area)
            if needs_ocr(text):
                method = "blank" if largest < 0.2 and not text.strip() else "needs_ocr"
            else:
                method = "embedded_ocr" if largest > 0.7 else "native"
            pages.append({"page": number, "text": text, "method": method})
    return pages


def docx_pages(path: Path) -> list[dict]:
    """Word files have no fixed pages, so the whole file is one unit and says so."""
    import docx
    from docx.table import Table

    parts = []
    for block in docx.Document(str(path)).iter_inner_content():
        if isinstance(block, Table):
            parts += [" | ".join(cell.text.strip() for cell in row.cells) for row in block.rows]
        else:
            parts.append(block.text)
    return [{"page": 1, "text": "\n".join(parts), "method": "native", "paged": False}]


def html_pages(path: Path) -> list[dict]:
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(path.read_bytes(), "lxml", from_encoding="windows-1252")
    for item in soup(["script", "style", "head"]):
        item.decompose()
    lines = [
        re.sub(r"\s+", " ", block.get_text(" ")).strip()
        for block in soup.find_all(["p", "h1", "h2", "h3", "h4", "li", "td"])
        if not block.find(["p", "li", "td"])
    ]
    text = "\n".join(line for line in lines if line)
    return [{"page": 1, "text": text, "method": "native", "paged": False}]


def read_document(path: Path, kind: str) -> list[dict]:
    readers = {"pdf": pdf_pages, "docx": docx_pages, "html": html_pages}
    if kind not in readers:
        return [{"page": 1, "text": "", "method": "needs_ocr"}]
    return readers[kind](path)


def ocr_engine(threads: int = 4):
    from rapidocr import RapidOCR

    return RapidOCR(
        params={
            "Global.log_level": "error",
            # A larger detection size was slower on this corpus and read no more text.
            "Det.limit_type": "max",
            "Det.limit_side_len": 1280,
            "EngineConfig.onnxruntime.intra_op_num_threads": threads,
        }
    )


def render(path: Path, kind: str, number: int, dpi: int = RENDER_DPI):
    from PIL import Image

    if kind != "pdf":
        return Image.open(path).convert("RGB")
    import pypdfium2 as pdfium

    with pdfium.PdfDocument(path) as document:
        page = document[number - 1]
        # Some scans declare a very large paper size. Keep the longest side to a sane limit.
        scale = min(dpi / 72, 3000 / max(page.get_width(), page.get_height()))
        return page.render(scale=scale).to_pil().convert("RGB")


def ocr_page(engine, image) -> dict:
    """Return the text with boxes in image pixels and the confidence the engine reported."""
    import numpy

    result = engine(numpy.asarray(image))
    boxes = []
    if result.txts:
        for corners, text, score in zip(result.boxes, result.txts, result.scores, strict=True):
            xs, ys = [float(p[0]) for p in corners], [float(p[1]) for p in corners]
            boxes.append(
                {
                    "text": text,
                    "score": round(float(score), 4),
                    "x0": math.floor(min(xs)),
                    "y0": math.floor(min(ys)),
                    "x1": math.ceil(max(xs)),
                    "y1": math.ceil(max(ys)),
                }
            )
    rows = group_lines(boxes)
    scores = [box["score"] for box in boxes]
    return {
        "text": "\n".join(" ".join(box["text"] for box in row) for row in rows),
        "confidence": round(statistics.mean(scores), 4) if scores else None,
        "low_confidence": [b["text"] for b in boxes if b["score"] < LOW_CONFIDENCE],
        "image_size": list(image.size),
        "lines": [box for row in rows for box in row],
    }
