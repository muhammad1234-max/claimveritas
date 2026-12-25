# ClaimVeritas Phase 1B report: Karachi property law corpus

For the supervisor. Date: 25 December 2026. Dataset `2026.12.25-1`, fingerprint `4e24735093170119`.

**Outcome.** Phase 1B is complete as a machine-built corpus. It holds readable text for 454 of 459 identified legal instruments, split into 40,840 provisions with page-level citations. No lawyer has reviewed it, and no provision is marked as confirmed current law. Phase 2 has not started. The website and the zoning dataset are unchanged.

**Most important finding.** The Federal Constitutional Court order of 12 May 2026 (C.P.L.A. 815-K of 2016, paragraph 16) recalled the Supreme Court's 2018 and 2019 orders that froze land-use change in Karachi. The assistant must not say that the freeze still stands because of those orders. The order is marked "not approved for reporting", and the authority's own withdrawal notice was not found.

## The 27 items

**1. Branch.** `karachi-version`, started from commit `7ffff8b`. Phase 1B commit: `9012b38`.

**2. Acquisition.** 461 of 465 registered documents are stored. Four links on official sites are broken or empty. No login or block was bypassed.

**3. Official sources.** 11 hosts, mainly the Sindh laws portal, the Pakistan Code, the Sindh Judicial Academy, SBCA, KDA, DHA Karachi, the High Court of Sindh and the Federal Constitutional Court.

**4. Instruments identified.** 459: 103 main laws, 238 amending, 29 rules and regulations, 61 judgments and 28 guidance papers and forms.

**5. Main laws acquired.** 103 (76 act, 24 ordinance, 2 order, 1 constitution).

**6. Amendments acquired.** 235 of 238 have readable text. 1,008 separate changes were read from them, and 717 point to a provision that we hold.

**7. Rules and regulations acquired.** 28 of 29.

**8. Notifications acquired.** 79 of 79. Most are SBCA amendments to the building regulations, so they are also counted in item 6.

**9. Judgments.** 60 of 61 (High Court of Sindh 40, Federal Constitutional Court 20). They are listed by case number only. Older Supreme Court judgments are missing, because its site blocks automated access.

**10. Documents downloaded.** 461 (430 MB).

**11. Pages processed.** 8,419.

**12. OCR pages.** 881 read by our OCR, 132 with an OCR layer from the publisher, and 179 not read. The unread pages all belong to the Finance Act, 2026.

**13. Structured provisions.** 40,840, including 7,852 sections, 11,047 subsections, 8,853 clauses and 8,045 regulations. Separately, 185 time limits from the Limitation Act were read row by row.

**14. Compared with page images.** 81 provisions in 19 documents: 64 passed, 8 passed in part, and 9 table rows failed on layout. No wrong word was found. Ten are OCR text from two clear pages. The rest have a text layer. The reader was the AI assistant, not a second person.

**15. Citation records.** 40,661 citations were made and checked by software, and 0 failed. 306 full records are stored. This proves the links, not the legal status.

**16. Cross-references.** 19,320 found: 8,952 resolved, 558 to a law only, 9,810 unresolved. Many unresolved ones are tax laws named in footnotes of the Income Tax Ordinance.

**17. Strongest domains.** Rent and eviction (24 of 34 questions have their main law), transfer of property, disputes over possession, and general building control law.

**18. Weakest domains.** Cantonment and DHA building rules, current commercial roads, tax and stamp rates, and inheritance shares.

**19. Limits on applicability.** 426 instruments are "current, unconfirmed", 27 have an incomplete amendment chain, 5 are historical and 1 has an unclear area. The Land Revenue Act copy shows none of the Sindh amendments that we hold.

**20. Question benchmark.** 216 questions, 43 held out. Main law held: 85. Part of the law held: 105. Main source missing: 11. Other: 15. These labels are drafts, not expert annotations.

**21. Documents to get by hand first.**

- Notification of the master plan authority withdrawing SBCA/PS-CE/2019/01 (August 2026)
- Current list of declared commercial roads and category changes
- Karachi Strategic Development Plan 2020: approved text, land use maps and approval notification
- KB&TPR amendments of 2025 and 2026 on commercial use of homes, fire safety and parking
- Registration (Amendment) Act, 2026 (Sindh Act IX of 2026)
- Stamp duty and registration fee schedule in force for 2026-27
- Sindh amendments to the Land Revenue Act, as one official consolidated text
- Current building and lease by-laws of Clifton, Faisal, Malir, Korangi Creek, Manora and Karachi cantonments

The full list has 21 entries, with the lawful route for each.

**22. Files.** 527 files, plus this report. New: `scripts/legal_corpus.py`, 15 modules in `backend/app/domains/karachi_property/legal_corpus/`, five test files and one helper, 484 data files in `data/karachi/legal_corpus/`, and the documents in `docs/karachi/legal-corpus/`. Changed: `backend/pyproject.toml` and `uv.lock` (a separate `corpus` group of tools that the website does not need), the CI install line, `README.md` and the setup guide. No website code, API code, database migration or zoning data was changed.

**23. Test results.** 

- `scripts/verify.py`: all nine checks passed. They cover secrets, lint, format, backend tests, API contract, zoning data, frontend lint, frontend types and zoning page checks.
- Backend tests: 331 passed, 12 skipped. The skipped ones need a test database, and they were not run in this phase.
- Tests on a clean copy without the downloaded files: 329 passed, 14 skipped.
- Browser checks of the zoning explorer and the sources page: passed on a local copy with a temporary database.
- Rebuild from the stored text: the same dataset fingerprint came out twice.

**24. Commands.** Rebuild everything from stored files:

```
backend\.venv\Scripts\python -X utf8 scripts\legal_corpus.py build
```

Run every check:

```
backend\.venv\Scripts\python scripts/verify.py
```

Single steps are `discover`, `acquire`, `extract`, `parse`, `references`, `validate`, `coverage`, `stats` and `check-updates`.

**25. Disk and time.** About 450 MB of raw data, kept out of Git, and about 16 MB of public index. OCR takes about two and a half hours from nothing on this computer. The other steps take about four minutes. No graphics card or paid service is used.

**26. Risks and debt.**

- OCR is weak on old scans. Clear scans had 0% to 1.6% wrong words. The two worst had 20% and 40%, and lost words such as "not". Pages with OCR confidence below 0.95 cannot be quoted. The OCR sample was only six passages.
- Amendment links and question labels were made by software or drafted with AI help. They need a check by a person, and the project has no legal reviewer.
- In the 2002 building regulations, 27 amended entries, mostly definitions, are still joined to the entry before them.
- Margin headings and footnotes sometimes sit inside a section's text. Known cases are flagged.
- Fee and tax tables were kept as text. Their columns were not checked.
- Reuse rights for the source texts are unclear, so the full text is not in the public repository. A deployed assistant needs a private store or a decision on rights.

**27. Recommended next milestone.** Phase 2A: retrieval only, with no generated answers. Build the search on this corpus and measure it on the question bank. Add the writing model only after the right provision is found reliably. In parallel, request the documents in item 21 and have two team members check 60 question links against the page images. A lawyer's check of the same links would be better, if one can be found.

## Answers to the closing questions

**Can the next milestone build a credible assistant?** Yes, if it is limited. It should quote provisions, ask for missing facts, show the status of each source and refuse when the source is missing.

**Which questions can be grounded now?** Rent and eviction outside cantonments, tenant reporting to the police, the need for building approval and the penalties, sale deeds and registration, the effect of a mutation, dispossession, time limits for court cases, and the advertising duties of builders.

**Which must stay unsupported?**

- Exact stamp duty, tax and fee amounts for 2026-27
- Whether a given plot can become commercial today
- Building rules inside cantonments, and which DHA by-law is current
- Inheritance shares beyond the text of section 4 of the 1961 Ordinance
- Whether a named project, builder or title is genuine
- Any prediction of a court result

**Which documents would help most?** The August 2026 notice of the master plan authority, the current list of commercial roads, the 2026 building amendments, the 2026-27 stamp duty table, and one official consolidated Land Revenue Act for Sindh.

**Which retrieval design?** Filter by area and status first. Then combine exact section lookup, keyword search and multilingual meaning search, and merge the results. Add parent sections, provisos and referenced sections. A free API model writes only from those provisions, and the existing code checks every citation. Zoning numbers come from the zoning tool, not from the model.

## Points where I departed from the brief, or suggest a change

- The Finance Act, 2026 (179 scanned pages) was not read by OCR. The Income Tax Ordinance copy, amended to 30 June 2026, is held.
- Full text is not published. The public files hold identifiers, positions and fingerprints.
- I suggest splitting Phase 2 into retrieval first and answers second. A wrong retrieval would otherwise look like a wrong model.
- The project has no legal reviewer. Until it has one, two team members should check key provisions against the page images, and the assistant should say that no lawyer has reviewed it. A law teacher or legal clinic could check a small sample before any public release.

## Ten demonstrations

These show the evidence that the corpus can give. They are not legal advice.

### 1. How much can my landlord raise the rent each year?

**Ask first**

- Is the property in a cantonment, such as Clifton or DHA?
- What does the written agreement say about increases?
- Has a Rent Controller fixed a fair rent?

**Law**

- Sindh Rented Premises Ordinance, 1979 (`CURRENT_UNCONFIRMED`)

**Provisions and pages**

- `srpo-1979--sja:s7`: [Sindh Rented Premises Ordinance, 1979, PDF page 5](https://sja.gos.pk/assets/Updated_Laws/Sindh%20Rented%20Premises%20Ordinance,1979.pdf#page=5)
- `srpo-1979--sja:s8`: [Sindh Rented Premises Ordinance, 1979, PDF page 5](https://sja.gos.pk/assets/Updated_Laws/Sindh%20Rented%20Premises%20Ordinance,1979.pdf#page=5)
- `srpo-1979--sja:s9`: [Sindh Rented Premises Ordinance, 1979, PDF page 5](https://sja.gos.pk/assets/Updated_Laws/Sindh%20Rented%20Premises%20Ordinance,1979.pdf#page=5)

**What the text says.** Section 7 bars rent above the agreed rate. If a Controller has fixed fair rent, it also bars rent above that rate. Section 8 lists what the Controller looks at. Section 9 says a fixed fair rent stays for three years, and no increase may pass ten percent a year on the existing rent.

**Amendments.** A 1984 Ordinance changed nearby text in this copy. We found no later change to section 9.

**Limits.** This law does not cover cantonments. The ten percent limit sits in a section on fair rent, so how courts apply it to rent set by agreement needs case law or a lawyer.

### 2. On what grounds can a tenant be evicted in Karachi?

**Ask first**

- Cantonment or not?
- Why does the landlord want the property back?
- Has the landlord filed a case, or only spoken or sent a message?

**Law**

- Sindh Rented Premises Ordinance, 1979 (`CURRENT_UNCONFIRMED`)

**Provisions and pages**

- `srpo-1979--sja:s13`: [Sindh Rented Premises Ordinance, 1979, PDF page 7](https://sja.gos.pk/assets/Updated_Laws/Sindh%20Rented%20Premises%20Ordinance,1979.pdf#page=7)
- `srpo-1979--sja:s14`: [Sindh Rented Premises Ordinance, 1979, PDF page 7](https://sja.gos.pk/assets/Updated_Laws/Sindh%20Rented%20Premises%20Ordinance,1979.pdf#page=7)
- `srpo-1979--sja:s15`: [Sindh Rented Premises Ordinance, 1979, PDF page 8](https://sja.gos.pk/assets/Updated_Laws/Sindh%20Rented%20Premises%20Ordinance,1979.pdf#page=8)
- `srpo-1979--sja:s16`: [Sindh Rented Premises Ordinance, 1979, PDF page 9](https://sja.gos.pk/assets/Updated_Laws/Sindh%20Rented%20Premises%20Ordinance,1979.pdf#page=9)
- `srpo-1979--sja:s21`: [Sindh Rented Premises Ordinance, 1979, PDF page 11](https://sja.gos.pk/assets/Updated_Laws/Sindh%20Rented%20Premises%20Ordinance,1979.pdf#page=11)

**What the text says.** Section 13 allows eviction only as the Ordinance provides. Section 15(2) lists the grounds: unpaid rent, passing on the premises, another use, damage, nuisance, rebuilding, and the landlord's good-faith need. Section 16 covers rent during the case. Section 21 covers appeals.

**Amendments.** Section 15 was changed in 1980, 1984 and 2001. The copy marks each change with a footnote.

**Limits.** Clause (2)(i) of section 15 is shown only as asterisks in this copy. The result of a case depends on evidence.

### 3. Do I have to tell the police when I rent my flat to a tenant in Karachi?

**Ask first**

- On what date did the tenant get possession?
- Did a property dealer or the tenant already report it?

**Law**

- Sindh Information of Temporary Residents Act, 2015 (`CURRENT_UNCONFIRMED`)

**Provisions and pages**

- `temporary-residents-act-2015:s3`: [Sindh Information of Temporary Residents Act, 2015, PDF page 2](https://www.sindhlaws.gov.pk/setup/publications_SindhCode/PUB-NEW-19-000024.pdf#page=2)
- `temporary-residents-act-2015:s11`: [Sindh Information of Temporary Residents Act, 2015, PDF page 4](https://www.sindhlaws.gov.pk/setup/publications_SindhCode/PUB-NEW-19-000024.pdf#page=4)
- `temporary-residents-act-2015:s12`: [Sindh Information of Temporary Residents Act, 2015, PDF page 4](https://www.sindhlaws.gov.pk/setup/publications_SindhCode/PUB-NEW-19-000024.pdf#page=4)

**What the text says.** Section 3 says the dealer, landlord and tenant must give the police the tenant's information within 48 hours of possession. If one of them reports, the others are not liable. Section 11 sets a prison term of up to six months and a fine of Rs 10,000 to Rs 45,000 for a knowing breach.

**Amendments.** The Act repeals the Ordinance of March 2015. We hold both.

**Limits.** The page header of the official file names another Act, so the Act number must be confirmed. The rules on how to report were not found.

### 4. Do I need approval before I start building a house on my plot in Gulshan-e-Iqbal?

**Ask first**

- Who controls the plot (KDA, a society or another body)?
- Plot size and type
- Is this a new building or an addition?

**Law**

- Sindh Building Control Ordinance, 1979 (`AMENDMENT_CHAIN_INCOMPLETE`)

**Provisions and pages**

- `sbco-1979--sja:s6`: [Sindh Building Control Ordinance, 1979, PDF page 8](https://sja.gos.pk/assets/Updated_Laws/Sind%20Building%20Control%20Ordinance%2C%201979%20%28Amendments%20upto%20date%29.pdf#page=8)
- `sbco-1979--sja:s7-A`: [Sindh Building Control Ordinance, 1979, PDF page 10](https://sja.gos.pk/assets/Updated_Laws/Sind%20Building%20Control%20Ordinance%2C%201979%20%28Amendments%20upto%20date%29.pdf#page=10)
- `sbco-1979--sja:s19`: [Sindh Building Control Ordinance, 1979, PDF page 18](https://sja.gos.pk/assets/Updated_Laws/Sind%20Building%20Control%20Ordinance%2C%201979%20%28Amendments%20upto%20date%29.pdf#page=18)

**What the text says.** Section 6(1) bars construction before the Authority approves the plan and gives a no objection certificate. The explanation adds rebuilding, additions and alterations. Section 7-A allows sealing and demolition. Section 19 sets the penalty.

**Amendments.** SBCO amendments are held as separate files. Bracketed text in the copy shows changed words.

**Limits.** Fees, setbacks and floors come from the building regulations and the plot's own papers. The zoning tool covers part of that.

### 5. Is there still a ban on changing residential plots to commercial use in Karachi?

**Ask first**

- Which road and plot?
- Was any approval given earlier, and when?

**Law**

- C.P.L.A. 815-K of 2016 (`CURRENT_UNCONFIRMED`)

**Provisions and pages**

- `fcc-c-p-l-a-815-k-of-2016:para15`: [C.P.L.A. 815-K of 2016, PDF page 8](https://fccp.gov.pk/api/public/site/files/2c29afd5ac9d4e7f97dd520b0c1c8935130ec0978dedf833f2259dca7eec4caf#page=8)
- `fcc-c-p-l-a-815-k-of-2016:para16`: [C.P.L.A. 815-K of 2016, PDF page 9](https://fccp.gov.pk/api/public/site/files/2c29afd5ac9d4e7f97dd520b0c1c8935130ec0978dedf833f2259dca7eec4caf#page=9)

**What the text says.** Paragraph 16 of the order dated 12 May 2026 recalls the Supreme Court orders of 21 December 2018 and 22 January 2019, and the directions made under them. Paragraph 15 says the order does not make illegal construction legal.

**Amendments.** Press reports say the master plan authority withdrew its 2019 freeze in August 2026. We did not find the official notification.

**Limits.** The order is marked "not approved for reporting". Conversion of a given plot still needs approval. No current official road list was found.

### 6. I paid for a flat with a sale agreement but have no registered deed. Am I the owner?

**Ask first**

- Who has possession?
- What was paid, and when was the deed due?
- Is there a power of attorney?

**Law**

- Transfer of Property Act, 1882 (`CURRENT_UNCONFIRMED`)
- Registration Act, 1908 (Sindh text) (`AMENDMENT_CHAIN_INCOMPLETE`)
- Specific Relief Act, 1877 (`CURRENT_UNCONFIRMED`)
- Limitation Act, 1908 (`CURRENT_UNCONFIRMED`)

**Provisions and pages**

- `tpa-1882:s54`: [Transfer of Property Act, 1882, PDF page 24](https://pakistancode.gov.pk/pdffiles/administrator77923ce792b475e339e1f46ba0442da3.pdf#page=24)
- `tpa-1882:s53-A`: [Transfer of Property Act, 1882, PDF page 24](https://pakistancode.gov.pk/pdffiles/administrator77923ce792b475e339e1f46ba0442da3.pdf#page=24)
- `registration-sindh:s17`: [Registration Act, 1908 (Sindh text), PDF page 10](https://sja.gos.pk/assets/Updated_Laws/Sindh_Registration_Act.pdf#page=10)
- `registration-sindh:s49`: [Registration Act, 1908 (Sindh text), PDF page 23](https://sja.gos.pk/assets/Updated_Laws/Sindh_Registration_Act.pdf#page=23)
- `specific-relief-1877:s12`: [Specific Relief Act, 1877, PDF page 9](https://pakistancode.gov.pk/pdffiles/administratorf257754bbb3c6863d879492bc8cd8f6e.pdf#page=9)
- `limitation-1908:first-schedule.113`: [Limitation Act, 1908, PDF page 32](https://pakistancode.gov.pk/pdffiles/administrator3294e35255f255ea96b3356091fb4844.pdf#page=32)

**What the text says.** Section 54 says a sale of immoveable property worth Rs 100 or more needs a registered instrument. It also says a contract for sale does not itself create an interest in the property. Section 49 says an unregistered document that needed registration creates no right in the property. Section 53-A can protect a buyer who already has possession under a written contract. A buyer can also ask a court to enforce the contract. The Limitation Act table gives three years for that claim (article 113).

**Amendments.** The Registration (Amendment) Act, 2026 could not be read, because the official link is broken.

**Limits.** Whether a court orders the transfer depends on the facts. The three years run from the date fixed for performance or, if none was fixed, from notice of refusal.

### 7. Does a mutation in the revenue record prove that I own the land?

**Ask first**

- Is the land in the revenue record, or with KDA, DHA or a society?
- What is the date of the entry?

**Law**

- West Pakistan Land Revenue Act, 1967 (`AMENDMENT_CHAIN_INCOMPLETE`)

**Provisions and pages**

- `land-revenue-1967:s42`: [West Pakistan Land Revenue Act, 1967, PDF page 20](https://pakistancode.gov.pk/pdffiles/administratore28b1b7332386915d9316d75e71dec83.pdf#page=20)
- `land-revenue-1967:s45`: [West Pakistan Land Revenue Act, 1967, PDF page 22](https://pakistancode.gov.pk/pdffiles/administratore28b1b7332386915d9316d75e71dec83.pdf#page=22)
- `land-revenue-1967:s52`: [West Pakistan Land Revenue Act, 1967, PDF page 24](https://pakistancode.gov.pk/pdffiles/administratore28b1b7332386915d9316d75e71dec83.pdf#page=24)
- `land-revenue-1967:s53`: [West Pakistan Land Revenue Act, 1967, PDF page 24](https://pakistancode.gov.pk/pdffiles/administratore28b1b7332386915d9316d75e71dec83.pdf#page=24)

**What the text says.** Section 52 says an entry in the record of rights is presumed true until the contrary is proved or a new entry lawfully replaces it. Section 53 lets a person who is harmed by an entry sue for a declaration. So the entry is evidence that can be challenged.

**Amendments.** The main copy mentions none of the Sindh amendments that we hold. Its status is AMENDMENT_CHAIN_INCOMPLETE.

**Limits.** The answer must say that Sindh changes are not merged. Much city land is not held through the revenue record.

### 8. My father died before my grandfather. Do I get a share of my grandfather's house?

**Ask first**

- Which personal law applies?
- Who was alive when the grandfather died?
- Was there a gift or a will?

**Law**

- Muslim Family Laws Ordinance, 1961 (`CURRENT_UNCONFIRMED`)

**Provisions and pages**

- `mflo-1961:s2`: [Muslim Family Laws Ordinance, 1961, PDF page 2](https://pakistancode.gov.pk/pdffiles/administratoreecaf3b490e2d43d2e3b50c0c068b5d7.pdf#page=2)
- `mflo-1961:s4`: [Muslim Family Laws Ordinance, 1961, PDF page 3](https://pakistancode.gov.pk/pdffiles/administratoreecaf3b490e2d43d2e3b50c0c068b5d7.pdf#page=3)

**What the text says.** Section 4 says the children of a son or daughter who died earlier receive the share that the son or daughter would have received if alive.

**Amendments.** Bracketed text shows that section 4 was changed. Subsection (2) on the widow's share in a Shia family was added later.

**Limits.** Shares for Muslims come from personal law, and no statute lists them. Section 4 has also been challenged in court, so a lawyer must confirm its status.

### 9. Someone broke into my plot and took possession last month. What can I do?

**Ask first**

- The exact date
- Who had possession before?
- What papers support the claim?

**Law**

- Specific Relief Act, 1877 (`CURRENT_UNCONFIRMED`)
- Limitation Act, 1908 (`CURRENT_UNCONFIRMED`)
- Illegal Dispossession Act, 2005 (`CURRENT_UNCONFIRMED`)

**Provisions and pages**

- `specific-relief-1877:s8`: [Specific Relief Act, 1877, PDF page 7](https://pakistancode.gov.pk/pdffiles/administratorf257754bbb3c6863d879492bc8cd8f6e.pdf#page=7)
- `specific-relief-1877:s9`: [Specific Relief Act, 1877, PDF page 7](https://pakistancode.gov.pk/pdffiles/administratorf257754bbb3c6863d879492bc8cd8f6e.pdf#page=7)
- `limitation-1908:first-schedule.3`: [Limitation Act, 1908, PDF page 14](https://pakistancode.gov.pk/pdffiles/administrator3294e35255f255ea96b3356091fb4844.pdf#page=14)
- `illegal-dispossession-2005:s3`: [Illegal Dispossession Act, 2005, PDF page 2](https://pakistancode.gov.pk/pdffiles/administrator8af69a2733e5a880a7795e33df01e2e8.pdf#page=2)
- `illegal-dispossession-2005:s4`: [Illegal Dispossession Act, 2005, PDF page 3](https://pakistancode.gov.pk/pdffiles/administrator8af69a2733e5a880a7795e33df01e2e8.pdf#page=3)

**What the text says.** Section 9 lets a person who was put out without consent and without due course of law sue to recover possession, whatever other title is claimed. The Limitation Act table gives six months for that suit (article 3). The 2005 Act makes grabbing property an offence.

**Amendments.** Footnotes in section 9 show that the time limit was moved out of it in 1891.

**Limits.** The six months are short, so the date matters. A criminal complaint and a civil suit are separate steps.

### 10. Can a builder advertise flats before getting approval?

**Ask first**

- Which project?
- Does the advertisement show an approval number?

**Law**

- Sindh Building Control Ordinance, 1979 (`AMENDMENT_CHAIN_INCOMPLETE`)
- Competition Act, 2010 (`CURRENT_UNCONFIRMED`)

**Provisions and pages**

- `sbco-1979--sja:s12`: [Sindh Building Control Ordinance, 1979, PDF page 14](https://sja.gos.pk/assets/Updated_Laws/Sind%20Building%20Control%20Ordinance%2C%201979%20%28Amendments%20upto%20date%29.pdf#page=14)
- `competition-2010:s10`: [Competition Act, 2010, PDF page 9](https://pakistancode.gov.pk/pdffiles/administratore1b5ab79c2c1975670e6aa7fe57e57d6.pdf#page=9)

**What the text says.** Section 12(1) bars a builder from selling or advertising a building before written approval. The builder must also state the approval in the advertisement. Section 10 of the Competition Act bars deceptive marketing.

**Amendments.** Section 12 was changed later, as the footnote marks 17 and 18 show.

**Limits.** The corpus cannot say if a named project is approved. That needs SBCA's live list.
