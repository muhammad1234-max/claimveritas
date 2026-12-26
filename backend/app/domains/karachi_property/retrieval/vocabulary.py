"""A general dictionary for property questions: one everyday word, one plain legal meaning.

This replaces the sentence patterns of `glossary.py` in the Phase 2B settings. Three rules keep it
from learning a test set:

1. An entry is a word or a fixed short phrase of the language, never a pattern of a question.
2. Its meaning is one to four general words, never the wording of a section.
3. It names no law, no section number and no expected result.

Spelling is not listed. Roman Urdu has no fixed spelling, so words are compared by their sound:
makan, makaan and mkaan are one word, and so are qabza and kabza.

These are search aids, not translations with legal authority. The question itself is always
searched as it was written too.
"""

import re
from functools import lru_cache

# Roman Urdu word or phrase -> English. Several spellings with one sound need one entry.
ROMAN = {
    # People
    "malik": "owner",
    "maalik makan": "landlord",
    "makan malik": "landlord",
    "malkin": "landlord",
    "kirayedar": "tenant",
    "kiraidar": "tenant",
    "padosi": "neighbour",
    "parosi": "neighbour",
    "hamsaya": "neighbour",
    "waris": "legal heir",
    "wursa": "legal heirs",
    "warsa": "legal heirs",
    "behn": "sister",
    "behen": "sister",
    "behnon": "sisters",
    "behno": "sisters",
    "bhai": "brother",
    "bhaiyon": "brothers",
    "beta": "son",
    "beti": "daughter",
    "bete": "son",
    "betiyon": "daughters",
    "betiyan": "daughters",
    "biwi": "wife widow",
    "bewa": "widow",
    "shohar": "husband",
    "walid": "father deceased owner",
    "walida": "mother deceased owner",
    "walidain": "parents",
    "baap": "father",
    "abbu": "father",
    "ammi": "mother",
    "dada": "grandfather",
    "dadi": "grandmother",
    "nana": "grandfather",
    "pota": "grandson",
    "yateem": "orphan minor",
    "nabaligh": "minor guardian",
    "bacha": "child minor",
    "bache": "child minor",
    "khandan": "family",
    "rishtedar": "relative",
    "wakeel": "advocate",
    "gawah": "witness",
    "dalal": "property dealer broker",
    "thekedar": "contractor",
    "chowkidar": "watchman caretaker",
    "khareedar": "buyer",
    "bechne wala": "seller",
    "aurat": "woman",
    "khawateen": "women",
    # Property
    "makan": "house",
    "ghar": "house",
    "kothi": "house",
    "dukan": "shop",
    "daftar": "office",
    "karkhana": "factory",
    "zameen": "land",
    "zamin": "land",
    "jaidad": "property",
    "jaedad": "property",
    "plot": "plot",
    "chhat": "roof",
    "manzil": "storey floor",
    "manzila": "storey floor",
    "tehkhana": "basement",
    "deewar": "wall",
    "raasta": "right of way path",
    "gali": "street",
    "sarak": "road",
    "sadak": "road",
    "kamra": "room",
    "imarat": "building",
    "goth": "goth village",
    "katchi abadi": "katchi abadi",
    "gaz": "square yards",
    "gaj": "square yards",
    # Tenancy
    "kiraya": "rent",
    "kiraye": "rent rented premises",
    "bhara": "rent",
    "pagri": "premium pagri advance",
    "peshgi": "advance deposit",
    "marammat": "repairs",
    "nikal": "evict",
    "nikalna": "evict eviction",
    "nikaal": "evict",
    "bedakhal": "eviction ejectment",
    "bedakhli": "eviction ejectment",
    "khali karna": "vacate eviction",
    "khali karwana": "vacate eviction",
    "khali karwaya": "vacate eviction",
    "khali karo": "vacate eviction",
    "khali karane": "vacate eviction",
    "khali": "vacant vacate",
    "bijli": "electricity",
    "pani": "water supply",
    "gas": "gas",
    # Possession and wrongs
    "qabza": "possession dispossession",
    "qabze": "possession dispossession",
    "qabiz": "occupier in possession",
    "tajawuz": "encroachment",
    "tajawuzat": "encroachment",
    "zabardasti": "by force",
    "zabardast": "by force",
    "najaiz": "illegal unauthorised",
    "ghair qanooni": "illegal unauthorised",
    "ghairqanooni": "illegal unauthorised",
    "qanooni": "lawful",
    "jaali": "forged",
    "jali": "forged",
    "naqli": "forged",
    "dhoka": "fraud cheating",
    "dhokha": "fraud cheating",
    "fraud": "fraud cheating",
    "chori": "theft",
    "jurm": "offence punishment",
    "saza": "punishment",
    "jurmana": "fine penalty",
    "dhamki": "criminal intimidation threat",
    # Sale and documents
    "khareedna": "purchase sale",
    "kharidna": "purchase sale",
    "kharidne": "purchase sale",
    "khareeda": "purchase sale",
    "bechna": "sell sale",
    "becha": "sale",
    "bech": "sell sale",
    "farokht": "sale",
    "sauda": "agreement to sell",
    "bayana": "earnest money agreement to sell",
    "biana": "earnest money agreement to sell",
    "registry": "registered sale deed registration",
    "rajistri": "registered sale deed registration",
    "mukhtarnama": "power of attorney",
    "mukhtar nama": "power of attorney",
    "mukhtar": "attorney agent",
    "muahida": "agreement contract",
    "moahida": "agreement contract",
    "iqrarnama": "agreement contract",
    "kaghaz": "documents",
    "kaghzat": "documents",
    "kagzat": "documents",
    "dastavez": "documents",
    "dastkhat": "signature execution",
    "naqal": "certified copy",
    "raseed": "receipt",
    "qeemat": "price",
    "keemat": "price",
    "paisa": "money",
    "paise": "money",
    "raqam": "money amount",
    "qist": "instalment",
    "qarz": "loan mortgage",
    "girvi": "mortgage",
    "rehan": "mortgage",
    "tohfa": "gift",
    "hiba": "gift hiba",
    "waseeyat": "will",
    "wasiyat": "will",
    # Inheritance and records
    "wirasat": "inheritance succession",
    "warasat": "inheritance succession",
    "wirsa": "inheritance succession",
    "tarka": "estate of deceased inheritance",
    "hissa": "share",
    "hisse": "share",
    "taqseem": "partition division",
    "batwara": "partition division",
    "intiqal": "mutation transfer death",
    "inteqal": "mutation transfer death",
    "fard": "record of rights",
    "khasra": "survey number",
    "milkiyat": "ownership title",
    "malkiyat": "ownership title",
    "naam": "in the name of ownership",
    "asal": "original real",
    "inteqal e jaidad": "transfer of property",
    # Building
    "tameer": "construction of building",
    "tamir": "construction of building",
    "banana": "construct building",
    "banane": "construct building",
    "bana": "construct",
    "naqsha": "building plan approval",
    "naqshe": "building plan approval",
    "naqshay": "building plan approval",
    "ijazat": "permission approval",
    "manzoori": "approval sanction",
    "manzoor": "approval sanction",
    "girana": "demolition",
    "gira": "demolition",
    "torna": "demolition",
    "mukammal": "completion",
    # Procedure
    "adalat": "court",
    "kachehri": "court",
    "muqadma": "suit case",
    "case": "suit case",
    "shikayat": "complaint",
    "darkhwast": "application",
    "notice": "notice",
    "apeel": "appeal",
    "faisla": "decision order",
    "hukum": "order",
    "qanoon": "law",
    "haq": "right",
    "huqooq": "rights",
    "muddat": "period of limitation",
    "miyaad": "period of limitation",
    "wapis": "recovery return",
    "wapas": "recovery return",
    "izafa": "increase",
    "barhana": "increase",
    "barha": "increase",
    "double": "increase",
    "idara": "authority",
    "thana": "police station",
    "thane": "police station",
    "society": "co-operative society",
    "tax": "tax",
    "saalana": "annual",
    "salana": "annual",
    "bina": "without",
    "baghair": "without",
    "bagair": "without",
    "pehle": "before",
    "baad": "after",
    "zaroori": "required",
}
# Urdu script. Endings are tried by `_urdu`, so the plain form is enough.
URDU = {
    "مالک مکان": "landlord",
    "کرایہ دار": "tenant",
    "کرایے دار": "tenant",
    "کرائے دار": "tenant",
    "مالک": "owner",
    "کرایہ": "rent",
    "کرایے": "rent",
    "کرائے": "rent",
    "مکان": "house",
    "گھر": "house",
    "دکان": "shop",
    "عمارت": "building",
    "زمین": "land",
    "پلاٹ": "plot",
    "فلیٹ": "flat apartment",
    "جائیداد": "property",
    "جائداد": "property",
    "رہائشی": "residential",
    "کمرشل": "commercial",
    "تجارتی": "commercial",
    "قبضہ": "possession dispossession",
    "قبضے": "possession dispossession",
    "ناجائز": "illegal unauthorised",
    "غیر قانونی": "illegal unauthorised",
    "زبردستی": "by force",
    "تجاوزات": "encroachment",
    "نکال": "evict",
    "بے دخل": "eviction ejectment",
    "بے دخلی": "eviction ejectment",
    "خالی": "vacate",
    "بجلی": "electricity",
    "پانی": "water supply",
    "گیس": "gas",
    "وراثت": "inheritance succession",
    "ورثا": "legal heirs",
    "ورثاء": "legal heirs",
    "وارث": "legal heir",
    "ترکہ": "estate of deceased inheritance",
    "حصہ": "share",
    "تقسیم": "partition division",
    "محروم": "deprive",
    "بہن": "sister",
    "بہنوں": "sisters women",
    "بیٹی": "daughter",
    "بیٹیوں": "daughters women",
    "بیٹے": "son",
    "بیٹوں": "sons",
    "بیٹا": "son",
    "بھائی": "brother",
    "بیوہ": "widow",
    "بیوی": "wife",
    "شوہر": "husband",
    "والد": "father deceased owner",
    "والدہ": "mother deceased owner",
    "دادا": "grandfather",
    "خواتین": "women",
    "رشتہ دار": "relative",
    "رشتہ داروں": "relatives",
    "پڑوسی": "neighbour",
    "انتقال": "mutation transfer death",
    "میوٹیشن": "mutation",
    "فرد": "record of rights",
    "ملکیت": "ownership title",
    "ثبوت": "proof evidence",
    "نام": "in the name of ownership",
    "رجسٹری": "registered sale deed registration",
    "رجسٹر": "registration",
    "رجسٹریشن": "registration",
    "معاہدہ": "agreement contract",
    "معاہدے": "agreement contract",
    "اسٹامپ پیپر": "stamp paper",
    "بیعانہ": "earnest money agreement to sell",
    "مختار نامہ": "power of attorney",
    "ہبہ": "gift hiba",
    "تحفہ": "gift",
    "وصیت": "will",
    "خرید": "purchase sale",
    "فروخت": "sale",
    "قیمت": "price",
    "رہن": "mortgage",
    "دستاویز": "document",
    "دستاویزات": "documents",
    "جعلی": "forged",
    "دھوکہ": "fraud cheating",
    "فراڈ": "fraud cheating",
    "جرم": "offence punishment",
    "سزا": "punishment",
    "جرمانہ": "fine penalty",
    "عدالت": "court",
    "حکم": "order",
    "مقدمہ": "suit case",
    "شکایت": "complaint",
    "اپیل": "appeal",
    "نوٹس": "notice",
    "قانون": "law",
    "حق": "right",
    "نقشہ": "building plan approval",
    "نقشے": "building plan approval",
    "تعمیر": "construction of building",
    "منزل": "storey floor",
    "اجازت": "permission approval",
    "منظوری": "approval sanction",
    "منظور": "approval sanction",
    "ادارے": "authority",
    "ادارہ": "authority",
    "ٹیکس": "tax",
    "سوسائٹی": "co-operative society",
    "بلڈر": "builder",
    "بغیر": "without",
    "واپس": "recovery return",
    "اضافہ": "increase",
    "بند": "disconnect stop",
    "پہلے": "before",
}
# Everyday English -> the plain legal word. Added to the question, never put in its place.
ENGLISH = {
    "apartment": "flat premises building",
    "kick out": "evict eviction",
    "kicked out": "evict eviction",
    "kicking": "evict eviction",
    "throw out": "evict eviction",
    "thrown out": "dispossessed evicted",
    "throwing": "evict eviction",
    "move out": "vacate eviction",
    "leave": "vacate eviction",
    "vacate": "vacate eviction",
    "removed": "evicted eviction",
    "remove": "eviction removal",
    "lock out": "dispossessed evicted",
    "locks": "dispossessed evicted",
    "landlord": "landlord",
    "landlady": "landlord",
    "lodger": "tenant",
    "renter": "tenant",
    "rented": "tenant rent premises",
    "renting": "tenant rent premises",
    "sublet": "sub-let without consent",
    "power cut": "discontinue electricity",
    "bills": "charges dues",
    "seller": "seller",
    "vendor": "seller",
    "bought": "buyer sale transfer",
    "buy": "buyer sale transfer",
    "buying": "buyer sale transfer",
    "sold": "sale transfer",
    "sell": "sale transfer",
    "selling": "sale transfer",
    "token": "earnest money agreement to sell",
    "token money": "earnest money agreement to sell",
    "advance": "advance earnest money",
    "papers": "documents title",
    "paperwork": "documents title",
    "fake": "forged forgery",
    "scam": "fraud cheating",
    "scammed": "fraud cheating",
    "cheated": "fraud cheating",
    "lied": "misrepresentation fraud",
    "lying": "misrepresentation fraud",
    "misleading": "misrepresentation false",
    "grabbed": "illegal dispossession occupied",
    "grabbers": "illegal dispossession",
    "mafia": "illegal dispossession property grabbers",
    "occupied": "dispossession illegal occupation",
    "squatter": "unauthorised occupation dispossession",
    "squatters": "unauthorised occupation dispossession",
    "stolen": "theft dispossession",
    "break in": "house-trespass",
    "enters": "trespass",
    "died": "deceased inheritance succession",
    "death": "deceased inheritance succession",
    "passed away": "deceased inheritance succession",
    "dead": "deceased inheritance succession",
    "inherit": "inheritance succession heirs",
    "inherited": "inheritance succession heirs",
    "inheritance": "inheritance succession heirs",
    "divide": "partition",
    "divided": "partition",
    "split": "partition",
    "joint": "co-owner joint partition",
    "nobody's": "unclaimed",
    "gifted": "gift",
    "give back": "return refund",
    "refund": "refund return",
    "money back": "refund compensation",
    "compensation": "compensation damages",
    "extension": "extend",
    "late": "delay default",
    "delay": "delay default",
    "delayed": "delay default",
    "cancel": "cancellation rescission",
    "cancelled": "cancellation",
    "back out": "breach of contract specific performance",
    "force": "specific performance",
    "refuses": "refusal",
    "permission": "approval permission",
    "permit": "approval permission",
    "allowed": "permitted",
    "storey": "storey floor",
    "floor": "storey floor",
    "floors": "storeys floors",
    "extra room": "addition alteration construction",
    "extend house": "addition alteration construction",
    "knock down": "demolition",
    "tear down": "demolition",
    "pull down": "demolition",
    "break": "demolition",
    "sealed": "sealing of building",
    "map": "building plan",
    "shop": "shop commercial premises",
    "clinic": "clinic health commercial",
    "school": "school education",
    "tuition": "education",
    "office": "office commercial",
    "business": "commercial use",
    "home": "house residential",
    "bungalow": "residential house",
    "garbage": "nuisance",
    "noise": "nuisance",
    "smell": "nuisance",
    "path": "easement right of way",
    "sunlight": "easement light air",
    "wall": "wall boundary",
    "footpath": "public property encroachment",
    "street": "public street encroachment",
    "park": "amenity park",
    "tell": "information",
    "inform": "information",
    "how long": "period limitation days",
    "how soon": "period limitation days",
    "deadline": "period limitation days",
    "too late": "limitation period",
    "punishment": "punishment offence penalty",
    "crime": "offence punishment",
    "illegal": "unlawful offence",
    "jail": "imprisonment punishment",
    "prison": "imprisonment punishment",
    "fine": "fine penalty",
    "sue": "suit",
    "lawsuit": "suit",
    "case": "suit",
    "stay order": "temporary injunction",
    "stay": "injunction",
    "stop": "injunction prohibit",
    "judge": "court",
    "complain": "complaint",
    "who decides": "powers authority",
    "in charge": "authority functions powers",
    "loan": "mortgage loan",
    "bank": "mortgage bank financial institution",
    "bounced": "dishonoured cheque",
    "overseas": "non-resident abroad",
    "abroad": "non-resident abroad",
    "sister": "women heir",
    "sisters": "women heirs",
    "daughter": "women heir",
    "daughters": "women heirs",
    "woman": "women",
    "wife": "wife",
    "child": "minor guardian",
    "children": "minor guardian heirs",
    "kids": "minor heirs",
    "caretaker": "servant licensee possession",
    "agent": "agent",
    "lift": "common areas maintenance",
    "lifts": "common areas maintenance",
    "maintenance": "maintenance common areas",
    "developer": "builder developer",
    "booked": "allottee booking",
    "booking": "allottee booking",
    "handover": "possession completion",
    "society": "co-operative society",
}
# Letters that people swap when they write Urdu with Latin letters.
SOUNDS = (
    (r"[^a-z]", ""),
    (r"a+y+[aei]*", "ai"),
    (r"kh", "K"),
    (r"gh", "G"),
    (r"ch+h?", "C"),
    (r"sh", "S"),
    (r"th", "t"),
    (r"dh", "d"),
    (r"ph", "f"),
    (r"q", "k"),
    (r"w", "v"),
    (r"x", "ks"),
    (r"(?:ai|ay|ei|ey|ee|ii|ie|y|e|i)+", "i"),
    (r"(?:oo|ou|ow|au|o|u)+", "u"),
    (r"a+", "a"),
    (r"([b-df-hj-np-tv-zKGCS])\1+", r"\1"),
    (r"(?<=[aiu])h$", ""),
    (r"(?<=[b-zKGCS])[ai]$", ""),
)
ENDINGS = ("وں", "یں", "ات", "ے", "ی", "ہ")
WORD = re.compile(r"[a-z]+(?:'[a-z]+)?|[\u0600-\u06ff]+|\d+(?:[.,]\d+)?")
MOST_WORDS = 3  # The longest phrase in the lists.


@lru_cache(maxsize=20000)
def sound(word: str) -> str:
    """One key for the ways to spell a Roman Urdu word. `qabza` and `kabzaa` share it."""
    for pattern, new in SOUNDS:
        word = re.sub(pattern, new, word)
    return word


def _table(entries: dict[str, str]) -> dict[str, str]:
    return {" ".join(map(sound, k.split())): v for k, v in entries.items()}


ROMAN_BY_SOUND = _table(ROMAN)
MIN_SOUND = 3  # Shorter keys are shared by too many unrelated words.
# Words that carry the grammar of an Urdu sentence. Two of them, or one with a known Urdu word,
# show that a question in Latin letters is not English.
GRAMMAR = frozenset(
    "kya hai hain hun hoon ho tha thi the ka ki ke ko se ne mein main mai par pe tak aur ya nahi "
    "nahin nai na mat kaise kab kahan kaun kis kisi kitna kitne kitni kyun kar karna karne karein "
    "karun karwana karwane karwaya raha rahi rahe sakta sakti sakte gaya gayi gaye jaye jata jati "
    "mera meri mere hamara hamari hamare uska uski apna apni apne woh wo yeh ye ab abhi bhi "
    "chahiye wala wale wali liye liya diya di hua hui hota hoti hogi hoga".split()
)
# English words with the same spelling. They prove nothing about the language.
SHARED = frozenset("the main par pe na ho di ya".split())


NEGATIVE = frozenset("nahi nahin nai mat نہیں مت".split())


def is_roman_urdu(normalized: str) -> bool:
    words = set(WORD.findall(normalized))
    sure = len(words & (GRAMMAR - SHARED))
    known = len({w for w in words if w in ROMAN and w not in ENGLISH})
    return sure >= 2 or (sure >= 1 and known >= 1) or known >= 2


def _roman(words: list[str], english=frozenset()) -> str | None:
    """`english` holds the words of the laws, so that "valid" is never read as "walida"."""
    exact = " ".join(words)
    if exact in ROMAN:
        return ROMAN[exact]
    if all(w in english for w in words):
        return None
    key = " ".join(map(sound, words))
    return ROMAN_BY_SOUND.get(key) if len(key) >= MIN_SOUND else None


def _urdu(words: list[str]) -> str | None:
    phrase = " ".join(words)
    if phrase in URDU:
        return URDU[phrase]
    if len(words) == 1:
        for ending in ENDINGS:
            stem = phrase.removesuffix(ending)
            if stem != phrase and len(stem) > 2:
                for form in (stem, stem + "ہ", stem + "ی"):
                    if form in URDU:
                        return URDU[form]
    return None


def look_up(normalized: str, language: str, english=frozenset()) -> list[tuple[str, str]]:
    """Every known word of the question with its meaning, longest phrases first, in order."""
    words = WORD.findall(normalized)
    found, n = [], 0
    while n < len(words):
        for size in range(min(MOST_WORDS, len(words) - n), 0, -1):
            part = words[n : n + size]
            meaning = _urdu(part)
            if meaning is None and language == "roman-ur":
                meaning = _roman(part, english)
            if meaning is None:
                meaning = ENGLISH.get(" ".join(part))
            if meaning:
                found.append((" ".join(part), meaning))
                n += size
                break
        else:
            n += 1
    return found


def restate(normalized: str, language: str, english=frozenset()) -> str:
    """The question in plain English words. Known words are translated, unknown Urdu words are
    left out, and English words stay. Numbers and "without" are kept. Nothing is added about
    facts, laws or results."""
    if language == "en":
        extra = [meaning for _, meaning in look_up(normalized, language, english)]
        return "; ".join(dict.fromkeys(extra))
    words, out, n = WORD.findall(normalized), [], 0
    while n < len(words):
        for size in range(min(MOST_WORDS, len(words) - n), 0, -1):
            part = words[n : n + size]
            meaning = _urdu(part) or (_roman(part, english) if language == "roman-ur" else None)
            if meaning:
                out.append(meaning)
                n += size
                break
        else:
            word = words[n]
            n += 1
            if word in NEGATIVE:
                out.append("not")
            elif word.isdigit() or (word.isascii() and word not in GRAMMAR and len(word) > 2):
                out.append(word)
    return " ".join(dict.fromkeys(" ".join(out).split()))
