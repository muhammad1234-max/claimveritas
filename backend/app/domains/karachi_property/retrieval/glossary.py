"""Everyday words, in English, Roman Urdu and Urdu, and the words that the laws use for them.

Each concept lists what people write, the statute's own words, and the legal areas it points to.
The areas are hints that move results a little. They never exclude anything. The user's question
is always searched as written too, so a wrong hint cannot hide the right law.

These are search aids written for this project, not translations with legal authority.
"""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Concept:
    name: str
    said: re.Pattern
    law: str  # Words found in the laws, used as an extra search.
    domains: str = ""  # Letters from the coverage report, such as "C" for tenancy.
    topic: bool = True  # False for a word that does not show a property question by itself.


def _concept(name, said, law, domains="", topic=True):
    return Concept(name, re.compile(rf"(?:{said})", re.I), law, domains, topic)


CONCEPTS = (
    _concept(
        "landlord",
        r"\blandlord\w*|\bma+lik[ -]?e?[ -]?maka+n|\bmaka+n ma+lik|\bmalik\b(?=.*kir)"
        r"|مالک مکان",
        "landlord",
        "C",
    ),
    _concept(
        "tenant", r"\btenan\w*|\bkira[iy]a?e?y?e?[ -]?da+r\w*|کرایہ دار|کرایے دار", "tenant", "C"
    ),
    _concept(
        "rent",
        r"\brent(?:s|ed|ing|al)?\b|\bkira[iy]a+\b|\bkiraye\b|کرایہ|کرایے",
        "rent premises",
        "C",
    ),
    _concept(
        "rent increase",
        r"(?:rais|increas|doubl|hik|barh|bharh|zyada).*(?:rent|kira)"
        r"|(?:rent|kira\w*).*(?:rais|increas|doubl|hik|barh|bharh|zyada)|کرایہ.*(?:بڑھ|اضاف)",
        "fair rent increase of rent ten percent per annum limit",
        "C",
    ),
    _concept(
        "eviction",
        r"\bevict\w*|\beject\w*|\bvacat\w+|\bkhali\b|خالی|نکال"
        r"|(?:throw|thrown|kick|kicked|put|remove[ds]?).{0,30}(?:out|rent|tenan|shop|flat|house)"
        r"|(?:leave|quit).{0,25}(?:apartment|flat|house|home|shop|premises|friday|immediately"
        r"|\bby\b)"
        r"|landlord.{0,40}\bleave\b|change the locks|\bnika+l",
        "eviction of tenant evicted vacant possession of premises",
        "CG",
    ),
    _concept(
        "rent default",
        r"(?:late|behind|missed|arrear|default|month).{0,30}\brent\b"
        r"|\brent\b.{0,40}(?:late|behind|missed|arrear|default|refus)",
        "failed to pay rent arrears of rent deposit of rent Controller",
        "C",
    ),
    _concept(
        "rent court", r"\brent controller|\brent court", "Controller application eviction", "C"
    ),
    _concept(
        "personal need",
        r"(?:need|want|require).{0,40}(?:himself|his son|her son|own use|personal)"
        r"|personal (?:use|need|requirement)|zati zaroorat",
        "requires the premises in good faith for his own occupation or use",
        "C",
    ),
    _concept(
        "utilities cut",
        r"(?:cut|disconnect|stop|shut|band).{0,40}(?:water|electric|gas|bijli|pani)"
        r"|(?:water|electric|gas|bijli|pani).{0,40}(?:cut|disconnect|stop|band)|بجلی|پانی",
        "discontinue service such as electricity, gas or water amenities",
        "C",
    ),
    _concept(
        "deposit",
        r"security deposit|\badvance\b.{0,30}(?:rent|landlord|tenan)|\bpagri\b",
        "advance rent security deposit premium",
        "C",
        False,
    ),
    _concept("repairs", r"\brepair\w*|\bmarammat|white ?wash", "repairs of premises", "C", False),
    _concept(
        "police information",
        r"(?:police|thana|thane|thanay).*(?:tenan|kira|rent)"
        r"|(?:tenan|kira|rent).*(?:police|thana|thane|thanay)",
        "information of temporary residents tenant police landlord property dealer",
        "C",
    ),
    _concept(
        "dispossession",
        r"\bqab[zj]a+\w*|\bkab[zj]a+\w*|قبضہ|قبضے|land grab|land mafia"
        r"|(?:tak|occup|grab|encroach)\w*.{0,30}(?:my|our|the) (?:\w+ )?(?:plot|land|house|flat"
        r"|property)"
        r"|taken possession|(?:my|our) .{0,30}(?:occupied|grabbed)|dispossess\w*"
        r"|thrown out|refuses to leave",
        "dispossess grab control or occupy property without lawful authority illegal possession",
        "G",
    ),
    _concept(
        "recover possession",
        r"(?:back|wapis|wapas|recover|restore).{0,40}(?:possession|qabza|land|in\b)"
        r"|(?:possession|qabza|land).{0,30}(?:back|wapis|wapas|restor)|واپس",
        "recovery of possession of immoveable property suit restoration of possession",
        "G",
    ),
    _concept(
        "trespass",
        r"trespass\w*|enter\w* my (?:house|home|land)|without permission",
        "criminal trespass house-trespass",
        "G",
        False,
    ),
    _concept(
        "stay order",
        r"\bstay order|\binjunction|stop (?:someone|him|them|her).{0,40}(?:build|sell|land)"
        r"|while (?:the|my) case",
        "temporary injunction perpetual injunction restrain",
        "G",
        False,
    ),
    _concept(
        "public encroachment",
        r"encroach\w*|(?:public|our).{0,15}(?:street|road|footpath|gali)|tajawuza+t|تجاوزات",
        "encroachment on public property removal",
        "GK",
    ),
    _concept(
        "time limit",
        r"how (?:long|soon|many (?:days|years))|time limit|limitation|\d+ years|kitne din",
        "within days period of limitation",
        "",
        False,
    ),
    _concept(
        "adverse possession",
        r"(?:lived|living|possession|occupied).{0,40}\d+ years",
        "possession of immoveable property dispossessed twelve years easement twenty years",
        "GE",
    ),
    _concept(
        "inheritance",
        r"\binherit\w*|\bheirs?\b|\bwirasa+t\w*|\bwarasa+t\w*|\bwaris\w*"
        r"|وراثت|ورثا|وارث|انتقال|(?:father|mother|dada|walid|husband|parents?"
        r"|grandfather).{0,30}(?:died|death|dead)"
        r"|\bdada\b|\bsuccession\b|died|will\b(?= (?:of|made))",
        "succession heirs inheritance deceased",
        "F",
    ),
    _concept(
        "women's share",
        r"(?:sister|daughter|woman|women|behn\w*|beti\w*|widow|بہن|بیٹی|بیٹیوں|خواتین).{0,60}"
        r"(?:share|inherit|hiss|wira|haq|وراثت|حصہ|محروم|تقسیم)"
        r"|(?:inherit|hiss|wira|share|وراثت).{0,60}(?:sister|daughter|woman|women|behn|beti"
        r"|widow|بہن|بیٹ)",
        "depriving women from inheriting property Muslim Personal Law Shariat succession",
        "F",
    ),
    _concept(
        "succession certificate",
        r"succession certificate|letters? of administration|\bnadra\b",
        "letters of administration succession certificate legal heirs",
        "F",
    ),
    _concept("gift", r"\bgift\w*|\bhiba\b|\btohf\w*|ہبہ|تحفہ", "gift donor donee hiba", "F"),
    _concept(
        "partition",
        r"partition|(?:divide|share).{0,30}(?:house|home|property)|joint (?:house|property)"
        r"|batwara|taqseem|won.?t sell or divide",
        "partition suit sale instead of division shareholders",
        "FG",
    ),
    _concept(
        "registration",
        r"\bregistr[yi]\w*|\bregister\w*|\bsub-?registrar|\brajistri|رجسٹر",
        "registration of documents registered instrument compulsory",
        "D",
    ),
    _concept(
        "sale",
        r"\bsale\b|\bsell\w*|\bsold\b|\bbuy\w*|\bbought\b|\bpurchas\w*|\bkhar[ie]+d\w*"
        r"|\bbech\w*|\bfarokht|فروخت|خرید",
        "sale of immoveable property buyer seller",
        "D",
    ),
    _concept(
        "agreement to sell",
        r"agreement to sell|sale agreement|token (?:money)?|\bbayana|\bbiana|\bsauda\b"
        r"|refuses to sell|اسٹامپ|معاہد",
        "contract for sale specific performance",
        "D",
    ),
    _concept(
        "sale deed", r"sale deed|\bconveyance|title deed|\bdeeds?\b", "sale deed conveyance", "D"
    ),
    _concept(
        "second buyer",
        r"(?:sold|sell).{0,40}(?:someone else|another|twice)|two deeds",
        "subsequent transferee for value without notice priority of registered document",
        "D",
    ),
    _concept(
        "power of attorney",
        r"power[ -]of[ -]attorney|\bmukhta+r ?na+ma|\bgpa\b|\battorney\b|مختار نامہ",
        "power-of-attorney donee principal agent executed authenticated",
        "D",
    ),
    _concept(
        "stamp duty", r"stamp duty|stamp paper", "stamp duty chargeable instrument schedule", "L"
    ),
    _concept(
        "land record",
        r"\bmutation|\bfard\b|\bintiqa+l|record of rights|land record|\bpatwari"
        r"|\bmukhtiarkar|فرد|میوٹیشن|na+m (?:par|kaise)|naam",
        "mutation record-of-rights entries land revenue",
        "E",
    ),
    _concept(
        "title",
        r"\btitle\b|\bowner(?:ship)?\b|\bmilk[iy]*at|\bmalkiat|ملکیت|\bi own\b|who owns"
        r"|\bownership papers",
        "title ownership of property declaration",
        "E",
        False,
    ),
    _concept(
        "benami",
        r"\bbenami|in (?:my|his|her) (?:brother|wife|son|father|sister)\S* name",
        "benami transaction benamidar",
        "E",
    ),
    _concept(
        "forgery",
        r"\bfake\b|\bforg\w+|\bfraud\w*|\bjaali|\bjali\b|جعلی",
        "forgery forged document cancellation of instrument cheating",
        "G",
    ),
    _concept(
        "minor's property",
        r"\bminor'?s?\b|(?:child|children).{0,30}(?:own|property|sold|sell)"
        r"|owned by a child",
        "guardian of property of ward minor sale permission of the Court",
        "D",
    ),
    _concept(
        "building approval",
        r"\bnaq?sh\w*|\bnakshay?\b|building plan|approved plan|نقش"
        r"|(?:approv|permission|permit|manzoor|sanction|اجازت).{0,40}(?:build|construct|house"
        r"|naqsh|plan|tameer)"
        r"|(?:build|construct|tameer|تعمیر).{0,40}(?:approv|permission|permit|manzoor|sanction)",
        "approval of plan of building no objection certificate Authority constructed",
        "A",
    ),
    _concept(
        "construction",
        r"\bconstruct\w*|\bbuild(?:s|ing|ings)?\b|\bbuilt\b|\bta+me+r\w*|تعمیر|\bmanz[ie]l"
        r"|\bfloors?\b"
        r"|\bstor(?:e?y|eys|ies)\b|\bchath?at",
        "construction of building",
        "A",
    ),
    _concept(
        "illegal construction",
        r"(?:illegal|without (?:approval|permission)|unauthori[sz]ed|bina|baghair).{0,40}"
        r"(?:floor|build|construct|manzil|naqsh)|\bdeviat\w+|\bsealed\b|\bdemolish\w*|break it"
        r"|\bgira",
        "violation demolished sealing of the building penalty contravention",
        "A",
    ),
    _concept("regularisation", r"regulari[sz]\w*", "regularization of violation fee", "A", False),
    _concept(
        "completion",
        r"completion certificate|occupancy|completion plan",
        "completion of building completion plan occupancy certificate",
        "A",
    ),
    _concept(
        "open space",
        r"open space|set ?back|in front of a|\bcos\b",
        "compulsory open space building bulk standards front side rear",
        "A",
    ),
    _concept("basement", r"\bbasement|\btehkhana", "basement residential plots", "A"),
    _concept("parking", r"\bparking", "parking space requirements floor area", "A", False),
    _concept(
        "floor ratio",
        r"floor area ratio|\bfar\b(?! )|high density|extra floors",
        "FAR floor area ratio high density zone plot ratio",
        "B",
    ),
    _concept(
        "dangerous building",
        r"dangerous|collaps\w*|cracked|balcony fell",
        "dangerous buildings likely to collapse repairs demolition",
        "A",
    ),
    _concept(
        "land use",
        r"land use|commerciali[sz]\w*|\bconver(?:t|sion)|کمرشل"
        r"|(?:shop|dukaan|duka+n|clinic|school|office).{0,40}(?:house|home|ghar|bungalow"
        r"|residential)"
        r"|(?:house|home|ghar|bungalow|residential).{0,40}(?:shop|dukaan|duka+n|clinic|school"
        r"|office|commercial)",
        "change of land use residential plot converted commercial education health",
        "B",
    ),
    _concept(
        "master plan", r"master plan|development plan", "master plan site development scheme", "B"
    ),
    _concept(
        "plot division",
        r"\bmerg\w+|sub-?divi\w+|amalgamat\w+|plots?.{0,30}divided",
        "sub-division and amalgamation of plots",
        "B",
    ),
    _concept(
        "amenity plot", r"\bpark\b(?!ing)|amenity|playground", "amenity plot conversion park", "B"
    ),
    _concept(
        "builder",
        r"\bbuilders?\b|\bdeveloper|\bbooking|\bbooked|housing project|\bproject\b",
        "builder developer licence sale of building advertisement",
        "H",
    ),
    _concept(
        "late possession",
        r"(?:flat|project|builder|apartment|possession).{0,40}(?:late|delay|nahi di|not given|band)"
        r"|(?:possession|qabza|completion).{0,20}(?:late|delay|nahi|nai\b)",
        "building not completed by the date extend the period interest buyer",
        "H",
        False,
    ),
    _concept(
        "price increase",
        r"(?:rais|increas).{0,20}price|price.{0,20}(?:rais|increas)",
        "increase of sale price of building",
        "H",
    ),
    _concept(
        "apartment maintenance",
        r"maintenance|\blifts?\b|common area|residents'? (?:society|welfare)"
        r"|flat owners",
        "condominium maintenance society common area allottee",
        "H",
    ),
    _concept(
        "consumer",
        r"\bconsumer|misleading|false claim|\blied\b|bad service|real estate agent|estate agent"
        r"|property agent|property dealer",
        "misrepresentation deceptive false misleading representation services consumer",
        "I",
    ),
    _concept(
        "housing society",
        r"housing societ|co-?operative|\bsociety\b|bye-?laws",
        "co-operative society member Registrar",
        "J",
    ),
    _concept("DHA", r"\bdha\b|\bdefen[cs]e\b|ڈیفنس", "DHA Defence Housing Authority Karachi", "K"),
    _concept("cantonment", r"\bcantonment|\bcantt\b|\bcbc\b|کنٹونمنٹ", "cantonment Board", "K"),
    _concept(
        "katchi abadi",
        r"katchi ?aba+d\w*|کچی آبادی",
        "katchi abadi regularization development",
        "K",
    ),
    _concept("goth", r"\bgoths?\b|\bgoth-?abad|گوٹھ", "goth-abad housing scheme allotment", "K"),
    _concept("heritage", r"heritage|\bantiquit", "protected heritage preservation", "N"),
    _concept("railway land", r"railway", "railway land unauthorized occupation trespass", "N"),
    _concept(
        "capital gains",
        r"capital gain",
        "capital gains disposal of immovable property holding period",
        "L",
    ),
    _concept(
        "property tax",
        r"property tax|house tax|\b(?:saalana|salana) .{0,15}tax",
        "tax on annual value of buildings and lands urban immovable property",
        "L",
    ),
    _concept(
        "mortgage", r"\bmortgag\w*|\bbank\b|\bgirvi|equitable", "mortgage mortgaged property", "M"
    ),
    _concept(
        "land acquisition",
        r"acqui(?:re|red|sition)|public purpose",
        "acquisition of land compensation",
        "N",
    ),
    _concept(
        "cheque",
        r"\bche(?:que|ck)\b.{0,30}bounc|bounced|dishonou?red",
        "dishonestly issuing a cheque dishonoured",
        "",
        False,
    ),
    _concept(
        "new owner of rented premises",
        r"(?:rent|tenan|kira).{0,60}(?:\bsold\b|new (?:owner|landlord)|naya malik|\bbik\b)"
        r"|(?:\bsold\b|new (?:owner|landlord)|naya malik).{0,60}(?:rent|tenan|kira)",
        "change of ownership of premises in possession of the tenant, new owner shall intimate",
        "C",
    ),
    _concept(
        "enforcing an order",
        r"(?:order|decree|decision|faisla).{0,40}(?:carried out|enforc|execut|obey|implement|amal)"
        r"|(?:enforc|execut|implement)\w*.{0,30}(?:order|decree)",
        "execution of orders and decrees",
        "CG",
    ),
    _concept(
        "part performance",
        r"(?:paid|payment|took possession|possession).{0,60}"
        r"(?:no|not|never|without|unregistered).{0,25}(?:deed|regist)",
        "part performance contract to transfer immoveable property transferee took possession",
        "D",
    ),
    _concept(
        "property under litigation",
        r"(?:case|suit|litigation|muqadma|stay).{0,30}(?:pending|going on|in court|chal raha)"
        r"|under litigation|disputed (?:plot|property|house|land)|\blis pendens",
        "transfer of property pending suit relating thereto",
        "DG",
    ),
    _concept(
        "time to register",
        r"(?:how (?:soon|long|many days)|deadline|within|time limit|kitne din).{0,60}regist"
        r"|regist\w*.{0,40}(?:deadline|how (?:soon|long)|time limit|late)",
        "time for presenting documents for registration four months from the date of execution",
        "D",
    ),
    _concept(
        "copy of a deed",
        r"(?:lost|missing|copy|copies|duplicate|gum|naqal).{0,40}(?:deed|regist|document|papers)"
        r"|(?:deed|regist\w*|papers|kaghaz\w*).{0,25}(?:lost|missing|copy|copies|gum|naqal)",
        "registering officer certified copies of entries inspection of books and indexes",
        "DE",
    ),
    _concept(
        "rival deeds",
        r"(?:two|both|another|second) (?:sale )?(?:deeds?|agreements?|registr)"
        r"|one registered|unregistered",
        "registered documents relating to land take effect against unregistered documents",
        "D",
    ),
    _concept(
        "declaration of ownership",
        r"\bdeclar(?:ation|e|atory)\b|prove.{0,30}\bown",
        "suit for declaration of status or right to property",
        "EG",
    ),
    _concept(
        "seller was not the owner",
        r"real owner|actual owner|not the (?:real |true )?owner|asli malik|name was on",
        "transfer by ostensible owner good faith reasonable care",
        "DE",
    ),
    _concept(
        "late payment by the buyer",
        r"buyer.{0,40}(?:late|not pa|default|fail|delay)|(?:cancel|end|rescind).{0,30}agreement",
        "failure to perform at fixed time contract in which time is essential voidable rescission",
        "D",
    ),
    _concept(
        "fraud by the other side",
        r"\blied\b|\blying\b|\bcheat\w*|\bfraud\w*|\bdhok[ae]\w*|misl(?:ed|ead)|jhoo?t"
        r"|دھوکہ|فراڈ",
        "fraud misrepresentation consent to a contract voidable",
        "DG",
    ),
    _concept(
        "witnesses",
        r"\bwitness\w*|\bgawah\w*|گواہ",
        "number of witnesses attesting proof of execution of document",
        "D",
    ),
    _concept(
        "old case",
        r"(?:lost|decided|dismissed).{0,40}(?:case|suit)|case.{0,40}(?:again|dobara)"
        r"|file (?:it |the case )?again",
        "res judicata matter directly and substantially in issue in a former suit",
        "G",
    ),
    _concept(
        "which court",
        r"which court|what court|civil court|kis adalat|kaunsi adalat|\bjurisdiction\b",
        "jurisdiction of civil courts to try all suits of a civil nature barred",
        "G",
    ),
    _concept(
        "possession during the case",
        r"(?:possession|qabza).{0,40}(?:before|during|while|until|interim).{0,30}(?:case|trial|suit)",
        "mode of recovery of possession as an interim relief during trial",
        "G",
    ),
    _concept(
        "notice before a suit",
        r"notice.{0,30}(?:suing|sue|suit|case|court)|(?:suing|sue|suit).{0,40}notice",
        "notice for institution of suit against the Authority or its employees",
        "AG",
    ),
    _concept(
        "utility connection",
        r"(?:k-?electric|electric|gas|water|bijli|utility|meter).{0,50}(?:connection|meter|refus)"
        r"|\bmeter\b.{0,40}completion",
        "provision of utility services electric gas water connection completion certificate",
        "A",
    ),
    _concept(
        "society meeting",
        r"(?:general|annual) (?:body )?meeting|\bagm\b",
        "society shall call a general meeting of its members",
        "J",
    ),
    _concept(
        "society rules",
        r"bye?-?laws? of (?:a|the|my|our) society|society.{0,20}bye?-?law",
        "amendment of the bye-laws of a society resolution registered",
        "J",
    ),
    _concept(
        "society dispute",
        r"society.{0,60}(?:dispute|court|complain|someone else|cancel|refus)"
        r"|(?:dispute|court|complain).{0,60}society",
        "disputes touching the business of a society shall be referred to the Registrar",
        "J",
    ),
    _concept(
        "society taken over",
        r"(?:administrator|supersed|take over|cooperative housing authority)",
        "society failed to perform its duties Authority administrator supersession of committee",
        "J",
    ),
    _concept(
        "bad service",
        r"bad service|poor service|(?:faulty|defective).{0,20}service"
        r"|\bagent\b.{0,30}(?:lied|chea)",
        "provider of services liable to a consumer for damages faulty or defective services",
        "I",
    ),
    _concept(
        "consumer court",
        r"consumer court",
        "Consumer Court order claim filed defect refund compensation",
        "I",
    ),
    _concept(
        "school or clinic in a home",
        r"\bschool\b|\bclinic\b|\bhospital\b|\btuition|\bmadras",
        "residential plot within a residential neighbourhood used for education health purpose",
        "B",
    ),
    _concept(
        "shares without a will",
        r"(?:christian|hindu|parsi|without (?:a )?will|no will|intestate)",
        "intestate has left widow and lineal descendants distribution of property",
        "F",
    ),
    _concept("appeal", r"\bappeal\w*|\bapeel", "appeal order within thirty days", "", False),
    _concept(
        "penalty",
        r"\bpunish\w*|\bpenalt\w*|\bsa+za+\b|\bjurm\b|\bcrime\b|\boffen[cs]e\b|\bjurma+na|سزا|جرم",
        "punished with imprisonment fine offence",
        "",
        False,
    ),
    _concept(
        "complaint",
        r"\bcomplain\w*|\bshikaya+t|شکایت",
        "complaint application Authority",
        "",
        False,
    ),
    _concept(
        "plot",
        r"\bplots?\b|\bzamee?n\b|\bjaidad|\bjaayd\w+|زمین|پلاٹ|جائیداد|\bland\b|\bproperty\b",
        "land plot immoveable property",
        "",
    ),
    _concept(
        "home",
        r"\bgha+r\b|\bmaka+n\b|\bhouse\b|\bflat\b|\bapartment|\bshop\b|\bduka+n|مکان|گھر|دکان",
        "house building premises",
        "",
    ),
)

# Everyday places and who controls them. A place name is a hint and never settles the question.
PLACES = (
    (re.compile(r"\bdha city\b", re.I), ("DHA_CITY",)),
    (re.compile(r"\bdha\b|\bdefen[cs]e\b(?! officer)|ڈیفنس", re.I), ("DHA_KARACHI",)),
    (
        re.compile(r"\bclifton cantonment|\bcantonment board clifton|\bcbc\b", re.I),
        ("CLIFTON_CANTONMENT", "CANTONMENTS"),
    ),
    (
        re.compile(r"\bcantonment|\bcantt\b|کنٹونمنٹ|\bmanora\b|korangi creek", re.I),
        ("CANTONMENTS",),
    ),
    (re.compile(r"\bmda\b|\bmalir development", re.I), ("MDA_AREA",)),
    (re.compile(r"\blda\b(?!.*lahore)|\blyari development", re.I), ("LDA_AREA",)),
    (re.compile(r"\bkda\b", re.I), ("KDA_AREA",)),
    (re.compile(r"\brailway", re.I), ("RAILWAY_LAND", "FEDERAL_LAND")),
    (re.compile(r"\bkpt\b|\bport trust|\bport land", re.I), ("PORT_LAND",)),
    (re.compile(r"federal government", re.I), ("FEDERAL_LAND",)),
)
# These places hold more than one kind of land, so the place alone does not choose the rules.
MIXED_PLACES = re.compile(r"\bclifton\b(?! cantonment)|\bmalir\b(?! development)|\bfaisal\b", re.I)
ELSEWHERE = re.compile(
    r"\blahore\b|\bislamabad\b|\brawalpindi\b|\bpunjab\b|\bpeshawar\b|\bquetta\b|\bmultan\b"
    r"|\bfaisalabad\b|\bdubai\b|\bindia\b|لاہور|اسلام آباد|راولپنڈی",
    re.I,
)
# Common words, so that a question of filler is not mistaken for a question with content.
FILLER = frozenset(
    "a an the i me my we our you your he she it they them his her their is are was were be been do "
    "does did can could may might must shall should will would have has had am this that these "
    "those what which who whom whose when where why how if and or but not no nor so to of in on "
    "at by for from with about into over after before under again now then here there any some "
    "all please help tell show say says said want need get got go going problem issue question "
    "thing something nothing happened just also very much many more kya hai hain ka ki ke ko se "
    "mein main mera meri mere hum ab aur ya yeh ye woh wo kar karun karna karein kaise kahan kis "
    "ho hota hoti raha rahi rahe sakta sakte sakti hun nahi na par tak liye اور کی کا کے میں ہے "
    "ہیں کیا سے پر نے کو یہ وہ کر".split()
)
