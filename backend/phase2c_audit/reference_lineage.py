"""A second, separate reading of the references of the key.

It shares no code with the mapper of Phase 2C. One reference of the key becomes one or more
pinpoints, and each pinpoint is looked up by its own identifier in the stored corpus.
"""

import re
from dataclasses import dataclass, field

LAWS = {  # The name that the key prints, and the ids that hold the text of that law.
    "Arbitration Act 1940": ["arbitration-1940"],
    "Cantonments Act 1924": ["cantonments-1924"],
    "Cantonments Rent Restriction Act 1963": ["cantonment-rent-1963"],
    "Code of Civil Procedure 1908": ["cpc-1908"],
    "Contract Act 1872": ["contract-1872"],
    "Easements Act 1882": ["easements-1882"],
    "Guardians and Wards Act 1890": ["guardians-wards-1890"],
    "Illegal Dispossession Act 2005": ["illegal-dispossession-2005"],
    "Income Tax Ordinance 2001": ["ito-2001"],
    "Karachi Building and Town Planning Regulations 2002": ["kbtpr-2002"],
    "Karachi Building and Town Planning Regulations (Amendment) 2005":
        ["kbtpr-am-r-am-4-aug-2005"],
    "Karachi Building and Town Planning Regulations (Amendment) 2023": ["kbtpr-am-20230524"],
    "Limitation Act 1908": ["limitation-1908"],
    "Muslim Family Laws Ordinance 1961": ["mflo-1961"],
    "PDOHA Building Control and Town Planning Regulations 2020": ["dha-bctp-2020"],
    "Pakistan Penal Code 1860": ["ppc-1860"],
    "Qanun-e-Shahadat Order 1984": ["qanun-e-shahadat-1984"],
    "Registration (Sindh Amendment) Act 2024": ["registration-sindh-am-2024"],
    "Registration Act 1908": ["registration-1908", "registration-sindh"],
    "Sindh Registration Act 1908": ["registration-sindh"],
    "Sind Rented Premises Ordinance 1979": ["srpo-1979"],
    "Sindh Buildings Control Ordinance 1979": ["sbco-1979"],
    "Sindh Condominium Act 2014": ["condominium-2014"],
    "Sindh Consumer Protection Act 2014": ["consumer-2014"],
    "Sindh Cooperative Societies Act 2020": ["sindh-coop-2020"],
    "Sindh Finance Act 2026": ["sindh-finance-am-2026"],
    "Sindh Information of Temporary Residents Act 2015": ["temporary-residents-act-2015"],
    "Sindh Letters of Administration and Succession Certificates Act 2021":
        ["sindh-succession-2021"],
    "Sindh Public Property (Removal of Encroachment) Act 2010": ["encroachment-2010"],
    "Specific Relief Act 1877": ["specific-relief-1877"],
    "Stamp Act 1899": ["stamp-1899", "stamp-sindh"],
    "Succession Act 1925": ["succession-1925"],
    "Transfer of Property Act 1882": ["tpa-1882"],
    "West Pakistan Muslim Personal Law (Shariat) Application Act 1962":
        ["shariat-application-1962"],
}  # fmt: skip
# A judgment can be cited for the provision that it applies. These names occur in such citations.
THROUGH_JUDGMENT = (
    (r"Land Revenue Act (\d+)\u2013(\d+)", "land-revenue-1967", "s"),
    (r"Land Revenue Act (\d+)", "land-revenue-1967", "s"),
    (r"Partition Act (\d+)", "partition-1893", "s"),
    (r"TPA (\d+)", "tpa-1882", "s"),
    (r"PPC (\d+-?[A-Z]?)", "ppc-1860", "s"),
    (r"section (\d+) and rule \d+", "sindh-coop-2020", "s"),
    (r"section \d+ and rule (\d+)", "sindh-coop-rules-2020", "r"),
    (r"rule (67-[AB])", "land-revenue-rules-1968", "r"),
    (r"(?:reg )?(18-13)\b", "kbtpr-2002", "reg"),
)
CLAUSE = r"(?:\([0-9a-zA-Z]{1,5}\))"
SPAN = "\u2013"
STOP = re.compile(r"\b(?:inserting|including|proviso|rows?|table|and explanation)\b.*$", re.I)


@dataclass(frozen=True)
class Pinpoint:
    laws: tuple[str, ...]
    unit: str  # Such as s15, art103, o21r35, reg25-9.1, art23. Empty when no number is cited.
    clause: str = ""
    via: str = "STATUTE"  # STATUTE, JUDGMENT, GAZETTE or OFFICE
    text: str = ""


@dataclass
class Original:
    question: str
    index: int
    title: str
    notes: tuple[str, ...]
    pinpoint: str
    url: str
    page: str
    basis: str
    parts: list[Pinpoint] = field(default_factory=list)

    @property
    def lead(self) -> bool:
        return self.index == 0


def unit_name(text: str) -> str:
    """`7A`, `7-A` and `7-a` are one number. The dash inside `25-10.1` stays."""
    return re.sub(r"(?<=\d)-?([a-z]{1,2})$", r"\1", text.casefold().strip())


def roman(text: str) -> int:
    values = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    digits = [values[c] for c in text.upper()]
    return sum(-a if a < b else a for a, b in zip(digits, digits[1:] + [0], strict=True))


def _numbers(text: str, regulations: bool) -> list[tuple[str, str]]:
    """(number, clause) for each cited number, with every range written out."""
    number = r"\d+-\d+(?:\.\d+)*|\d+(?:\.\d+)+" if regulations else r"\d+(?:-?[A-Z]{1,2}\b)?"
    found = []
    for item in re.split(r",| and ", STOP.sub("", text)):
        item = item.strip()
        if re.fullmatch(rf"{CLAUSE}+", item) and found:  # `55(1)(a)–(c),(g)`
            found[-1] = (found[-1][0], f"{found[-1][1]},{item}")
            continue
        if both := re.fullmatch(rf"({number}){SPAN}({number})", item):
            found += [(n, "") for n in _between(both[1], both[2], regulations)]
        elif one := re.match(rf"({number})((?:{CLAUSE}|{SPAN})*)", item):
            if found and found[-1][0] == one[1]:  # `15(1),15(2)(ii)` is one section.
                found[-1] = (one[1], f"{found[-1][1]},{one[2]}")
            else:
                found.append((one[1], one[2]))
    return found


def _between(first: str, last: str, regulations: bool) -> list[str]:
    if regulations:
        head, _, a = first.rpartition(".")
        other, _, b = last.rpartition(".")
        if head != other:
            raise ValueError("A range of regulations has two parents")
        return [f"{head}.{n}" for n in range(int(a), int(b) + 1)]
    a, b = int(re.match(r"\d+", first)[0]), int(re.match(r"\d+", last)[0])
    numbers = [str(n) for n in range(a, b + 1)]
    if first != str(a):
        numbers[0] = first
    return numbers + ([last] if last != str(b) else [])


def pinpoints(title: str, text: str) -> list[Pinpoint]:
    laws = tuple(LAWS.get(title, ()))
    if not laws:
        via = "JUDGMENT" if "Court" in title else "GAZETTE" if "Gazette" in title else "OFFICE"
        found, taken = [], []
        for pattern, law, letter in THROUGH_JUDGMENT if via == "JUDGMENT" else ():
            for m in re.finditer(pattern, text):
                if any(a <= m.start(1) < b for a, b in taken):
                    continue
                taken.append(m.span(1))
                numbers = _between(m[1], m[2], False) if m.lastindex == 2 else [m[1]]
                found += [Pinpoint((law,), letter + unit_name(n), "", via, text) for n in numbers]
                if m.lastindex == 2:
                    taken.append(m.span(2))
        if via == "GAZETTE" and (m := re.match(r"(\d+-\d+)", text)):
            found.append(Pinpoint((), "reg" + m[1], "", via, text))
        return found or [Pinpoint((), "", "", via, text)]
    if "Regulations" in title:
        found = []
        if m := re.search(r"Schedule (\d+-?[A-Z])", text):
            found = [Pinpoint(laws, "schedule" + unit_name(m[1]), "", "STATUTE", text)]
            text = text[: m.start()]
        numbers = _numbers(re.sub(r"\b(?:item|ch) \d+,?", "", text), True)
        rows = [Pinpoint(laws, "reg" + n, c, "STATUTE", text) for n, c in numbers] + found
        return rows or [Pinpoint(laws, "", "", "STATUTE", text)]
    if m := re.match(r"Order ([IVXLC]+) rules? (.+)$", text):
        return [Pinpoint(laws, f"o{roman(m[1])}r{n}", c, "STATUTE", text)
                for n, c in _numbers(m[2], False)]  # fmt: skip
    rows = []
    if m := re.search(r"(?:(?:First )?Schedule(?: I)? )?article (\d+)", text):
        rows = [Pinpoint(laws, "art" + m[1], "", "STATUTE", text)]
        text = text[: m.start()]
    letter = "art" if title.startswith("Qanun") else "s"
    rows = [Pinpoint(laws, letter + unit_name(n), c, "STATUTE", text)
            for n, c in _numbers(text, False)] + rows  # fmt: skip
    return rows or [Pinpoint(laws, "", "", "STATUTE", text)]


def originals(row: dict) -> list[Original]:
    found = []
    if row["instrument"].strip():
        title, *notes = row["instrument"].split(" \u2022 ")
        found.append(Original(row["id"], 0, title, tuple(notes), row["pinpoint"],
                              row["source_url"], row["pdf_page"], row["lead_basis"]))  # fmt: skip
    for line in filter(str.strip, row["other_references"].split("\n")):
        left, right = line.rsplit(" \u2014 ", 1)
        title, *rest = left.split(" \u2022 ")
        url, _, basis = right.partition(" [")
        page = re.search(r"#page=(\d+)", url)
        found.append(Original(row["id"], len(found), title, tuple(rest[:-1]), rest[-1], url,
                              page[1] if page else "", basis.rstrip("]")))  # fmt: skip
    for o in found:
        o.parts = pinpoints(o.title, o.pinpoint)
    return found


def tail(key: str) -> str:
    """The short name of a stored provision, written as `Pinpoint.unit` writes it."""
    name = key.split(":", 1)[1]
    if m := re.fullmatch(r"o([IVXLC]+)\.r(\d+(?:-?[A-Z])?)", name):
        return f"o{roman(m[1])}r{unit_name(m[2])}"
    if m := re.fullmatch(r"(?:first-schedule|schedule-(?:i|1))\.(\d+)", name):
        return "art" + m[1]
    return unit_name(name) if name[:3] != "reg" else name


def index(rows) -> dict[tuple[str, str], str]:
    names = {}
    for r in rows:
        names.setdefault((r["instrument"], tail(r["key"])), r["key"])
    return names


def resolve(point: Pinpoint, names: dict) -> list[str]:
    return [names[law, point.unit] for law in point.laws if (law, point.unit) in names]


def group(references: list[dict], entries: list[Original]) -> list[list[dict]]:
    """The mapped references that came from each entry. Both lists keep the order of the key."""
    found, place = [], 0
    for o in entries:
        wanted = (o.title.strip(), [*o.notes, o.pinpoint], o.lead)
        rows = []
        while place < len(references):
            r = references[place]
            if (r["title"], r["locator"], r["lead"]) != wanted:
                break
            rows.append(r)
            place += 1
        found.append(rows)
    if place != len(references):
        raise ValueError("A mapped reference has no original")
    return found
