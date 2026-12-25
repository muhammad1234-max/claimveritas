# Results

**On questions it had never seen, the search puts a right provision in the first five results for 14 of 31 questions (45%).** On the questions used for development it reaches 80%. The first number is the one to believe. The search is not ready to feed a system that answers the public.

## Method

| Set | Questions | Labels | Used for |
|---|---|---|---|
| Development | 188 and 32 exact lookups | One group for each legal point. Any provision in a group settles it | All choices |
| Development, old labels | 173 | The draft labels of the Phase 1B question bank | Comparison with the held-out set, which has the same kind of labels |
| Held-out | 43, of which 31 name provisions | The draft labels of Phase 1B | One run, after the settings were frozen |

An AI wrote all labels and software checked that the provisions exist. No lawyer has reviewed them. The settings were frozen in [frozen_configuration.json](../../../data/karachi/retrieval/frozen_configuration.json) before the held-out run, and nothing in the search changed after it. The script refuses a second held-out run.

Five development questions have a similarity of 0.92 or more to a held-out question. They were kept, and they can only make the held-out result look better.

## Targets

| Target | Wanted | Development | Held-out |
|---|---|---|---|
| Exact lookup finds the provision first | 100% | 100% (32 of 32) | No such questions |
| Right law in the first 5 | 90% | 94.0% | **77.4%, missed** |
| Right provision in the first 5 | 80% | 80.2% | **45.2%, missed** |
| Recall@10 | 80% | 88.8% | **36.0%, missed** |
| MRR | 0.65 | 0.661 | **0.301, missed** |
| Citations that pass every check | 100% | 100% (3,778) | 100% (707) |
| Word search under 300 ms, P95 | 300 ms | 76 ms | 113 ms |
| Joined search under 2 s, P95 | 2 s | 760 ms | 247 ms |
| Reranked search under 5 s, P95 | 5 s | 4.3 s | 2.1 s |

With 31 questions, the held-out 45% has a 95% range of 29% to 62%. On development questions with the same kind of labels the result is 73% (65% to 80%), so different labels explain only a small part of the gap. Times vary with the load and heat of the laptop.

## Why the gap

The list of legal terms was written after reading the development questions. Without the list, the development result falls from 80% to 46%, which is almost the same as the held-out 45%. This suggests that the list fits the development questions and adds little for new ones. On held-out questions, meaning search alone (48%) was as good as the joined search, and word search was worse (32%). With 31 questions, the difference between 48% and 45% means nothing.

## Can the status be trusted?

No, not as a check that the evidence is enough. Of the 29 held-out questions that have labels and got `RELEVANT_EVIDENCE_FOUND`, 14 had no labelled provision in the first ten. Two of 6 held-out questions that needed another status were also called sufficient. On development questions this was 1 of 23.

## Experiments, development questions

| Experiment | Law in first 5 | Provision first | Provision in first 5 | Recall@5 | Recall@10 | P@5 | MRR | nDCG@10 | Points in package | Median ms | P95 ms |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A Exact lookup and word search | 0.946 | 0.485 | 0.820 | 0.789 | 0.879 | 0.264 | 0.630 | 0.621 | 0.879 | 49 | 76 |
| B Meaning search alone | 0.826 | 0.407 | 0.659 | 0.643 | 0.748 | 0.218 | 0.516 | 0.507 | 0.748 | 159 | 204 |
| C Word and meaning search joined | 0.940 | 0.539 | 0.802 | 0.783 | 0.888 | 0.267 | 0.661 | 0.644 | 0.888 | 195 | 430 |
| D Joined search with reranking | 0.940 | 0.509 | 0.808 | 0.789 | 0.888 | 0.265 | 0.648 | 0.638 | 0.888 | 3206 | 4283 |
| E Joined search with references | 0.940 | 0.539 | 0.802 | 0.783 | 0.888 | 0.267 | 0.661 | 0.644 | 0.896 | 518 | 772 |
| F The recommended system | 0.940 | 0.539 | 0.802 | 0.783 | 0.888 | 0.267 | 0.661 | 0.644 | 0.896 | 520 | 760 |

## Experiments, development questions with the old labels

| Experiment | Law in first 5 | Provision first | Provision in first 5 | Recall@5 | Recall@10 | P@5 | MRR | nDCG@10 | Points in package | Median ms | P95 ms |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A Exact lookup and word search | 0.901 | 0.468 | 0.780 | 0.511 | 0.603 | 0.194 | 0.608 | 0.519 | 0.603 | 119 | 246 |
| B Meaning search alone | 0.780 | 0.340 | 0.596 | 0.388 | 0.492 | 0.150 | 0.451 | 0.393 | 0.492 | 498 | 700 |
| C Word and meaning search joined | 0.901 | 0.461 | 0.731 | 0.507 | 0.638 | 0.190 | 0.584 | 0.518 | 0.638 | 378 | 628 |
| D Joined search with reranking | 0.901 | 0.447 | 0.723 | 0.499 | 0.638 | 0.186 | 0.577 | 0.515 | 0.638 | 2354 | 4270 |
| E Joined search with references | 0.901 | 0.461 | 0.731 | 0.507 | 0.638 | 0.190 | 0.584 | 0.518 | 0.687 | 292 | 435 |
| F The recommended system | 0.901 | 0.461 | 0.731 | 0.507 | 0.638 | 0.190 | 0.584 | 0.518 | 0.687 | 293 | 420 |

## Experiments, held-out questions

| Experiment | Law in first 5 | Provision first | Provision in first 5 | Recall@5 | Recall@10 | P@5 | MRR | nDCG@10 | Points in package | Median ms | P95 ms |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A Exact lookup and word search | 0.774 | 0.129 | 0.323 | 0.196 | 0.288 | 0.071 | 0.216 | 0.201 | 0.288 | 78 | 113 |
| B Meaning search alone | 0.806 | 0.258 | 0.484 | 0.326 | 0.391 | 0.110 | 0.356 | 0.322 | 0.391 | 275 | 338 |
| C Word and meaning search joined | 0.774 | 0.194 | 0.452 | 0.320 | 0.360 | 0.103 | 0.301 | 0.275 | 0.360 | 180 | 225 |
| D Joined search with reranking | 0.774 | 0.194 | 0.452 | 0.320 | 0.360 | 0.103 | 0.315 | 0.282 | 0.360 | 1636 | 2102 |
| E Joined search with references | 0.774 | 0.194 | 0.452 | 0.320 | 0.360 | 0.103 | 0.301 | 0.275 | 0.430 | 203 | 260 |
| F The recommended system | 0.774 | 0.194 | 0.452 | 0.320 | 0.360 | 0.103 | 0.301 | 0.275 | 0.430 | 200 | 246 |

"Points in package" counts the legal points that the evidence package covers after references were followed. References recovered 3 of 24 missed points on development questions and 5 of 52 on held-out ones. For every question with a labelled provision that has recorded changes, the package showed the changes (46 development, 7 held-out).

## One setting at a time, development questions

| Change | Provision first | Provision in first 5 | Recall@10 | MRR | Points in package |
|---|---|---|---|---|---|
| base | 0.539 | 0.802 | 0.888 | 0.661 | – |
| PostgreSQL ranking | 0.455 | 0.754 | 0.791 | 0.577 | – |
| no expansion | 0.281 | 0.461 | 0.524 | 0.368 | – |
| no adjustments | 0.371 | 0.701 | 0.822 | 0.514 | – |
| k=10 | 0.527 | 0.790 | 0.867 | 0.647 | – |
| k=60 | 0.467 | 0.790 | 0.876 | 0.616 | – |
| 30 candidates | 0.521 | 0.820 | 0.885 | 0.648 | – |
| 100 candidates | 0.527 | 0.814 | 0.882 | 0.656 | – |
| words 0.5 | 0.545 | 0.796 | 0.876 | 0.664 | – |
| meaning 0.5 | 0.515 | 0.802 | 0.882 | 0.644 | – |
| HNSW index | 0.539 | 0.802 | 0.888 | 0.661 | – |
| references, 1 step | 0.539 | 0.802 | 0.888 | 0.661 | 0.896 |
| references, 2 steps | 0.539 | 0.802 | 0.888 | 0.661 | 0.893 |
| references, 6 added | 0.539 | 0.802 | 0.888 | 0.661 | 0.893 |

Differences of two or three points are within the error of 167 questions. No setting was changed after this comparison.

## By area, development questions

| Part | Questions with labels | Law in first 5 | Provision in first 5 | Recall@10 | MRR |
|---|---|---|---|---|---|
| builders and apartments | 10 | 1.000 | 1.000 | 1.000 | 0.933 |
| building | 20 | 0.900 | 0.800 | 0.817 | 0.686 |
| consumer | 7 | 1.000 | 0.857 | 0.857 | 0.600 |
| cooperative societies | 7 | 1.000 | 0.714 | 1.000 | 0.681 |
| disputes and possession | 19 | 0.947 | 0.842 | 0.921 | 0.735 |
| inheritance and gifts | 13 | 0.923 | 0.769 | 1.000 | 0.620 |
| sale and registration | 22 | 0.909 | 0.818 | 0.841 | 0.617 |
| special areas | 9 | 0.778 | 0.333 | 0.667 | 0.297 |
| tax and finance | 5 | 1.000 | 1.000 | 1.000 | 0.900 |
| tenancy | 33 | 1.000 | 0.879 | 0.909 | 0.723 |
| title and records | 11 | 1.000 | 0.727 | 0.909 | 0.498 |
| zoning | 11 | 0.818 | 0.727 | 0.818 | 0.570 |

## By area, held-out questions

The numbers are too small to rank the areas.

| Part | Questions with labels | Law in first 5 | Provision in first 5 | Recall@10 | MRR |
|---|---|---|---|---|---|
| build | 2 | 1.000 | 1.000 | 1.000 | 0.750 |
| builder | 3 | 0.333 | 0.333 | 0.167 | 0.111 |
| consumer | 2 | 0.500 | 0.500 | 0.167 | 0.500 |
| coop | 2 | 1.000 | 0.000 | 0.000 | 0.042 |
| dispute | 4 | 0.750 | 0.250 | 0.062 | 0.097 |
| inherit | 3 | 0.667 | 0.000 | 0.083 | 0.052 |
| rent | 7 | 0.857 | 0.714 | 0.571 | 0.548 |
| sale | 4 | 0.750 | 0.250 | 0.250 | 0.062 |
| special | 1 | 1.000 | 1.000 | 1.000 | 1.000 |
| tax | 1 | 1.000 | 1.000 | 1.000 | 0.333 |
| title | 2 | 1.000 | 0.500 | 0.417 | 0.222 |

## By language

Development:

| Part | Questions with labels | Law in first 5 | Provision in first 5 | Recall@10 | MRR |
|---|---|---|---|---|---|
| en | 137 | 0.934 | 0.788 | 0.878 | 0.651 |
| roman-ur | 20 | 1.000 | 0.900 | 1.000 | 0.740 |
| ur | 10 | 0.900 | 0.800 | 0.800 | 0.640 |

Held-out:

| Part | Questions with labels | Law in first 5 | Provision in first 5 | Recall@10 | MRR |
|---|---|---|---|---|---|
| en | 27 | 0.852 | 0.518 | 0.414 | 0.345 |
| roman-ur | 3 | 0.333 | 0.000 | 0.000 | 0.000 |
| ur | 1 | 0.000 | 0.000 | 0.000 | 0.000 |

## By kind of question, development

| Part | Questions with labels | Law in first 5 | Provision in first 5 | Recall@10 | MRR |
|---|---|---|---|---|---|
| amended | 3 | 1.000 | 0.667 | 0.667 | 0.691 |
| historical | 2 | 1.000 | 1.000 | 1.000 | 1.000 |
| jurisdiction | 8 | 0.750 | 0.500 | 0.500 | 0.354 |
| natural | 154 | 0.948 | 0.818 | 0.911 | 0.672 |

| Part | Questions with labels | Law in first 5 | Provision in first 5 | Recall@10 | MRR |
|---|---|---|---|---|---|
| multi | 15 | 0.867 | 0.667 | 0.689 | 0.449 |
| single | 152 | 0.947 | 0.816 | 0.908 | 0.682 |

## Failures

33 of 167 development questions have no expected provision in the first five. For 23 of them the right law is there, but with another section. For 12, word search or meaning search alone had it in its first five and the joined list lost it. For 8, it is not among the first twenty at all.

An AI read each case and wrote the category, the reason and the remedy. Scores are in [failure_analysis.json](../../../data/karachi/retrieval/results/failure_analysis.json). The held-out failures have not been read, so that the set is not used for development.

| Question | Expected | First result | Place: joined / words / meaning | Category | Why | What would help |
|---|---|---|---|---|---|---|
| Q002: can i put a 3rd floor on my 120 yard house in north karachi or will sbca break it | sbco-1979:s6 | srpo-1979:s15 | 14 / – / 5 | TERMS | "house" and "tenant" words pulled the rent law | Tell building questions from rent questions |
| Q003: SBCA has sealed my building for a deviation from the approved plan. What can I do? | sbco-1979:s7-A | sbco-1979:s6 | 14 / 4 / 14 | TERMS | No term for a sealed building and how to answer a sealing order | Add review and appeal terms |
| Q004: Mere parosi ne bina naqshay ke chothi manzil bana li hai, shikayat kahan aur kis qanoon ke tehat karun? | sbco-1979:s7-A | sbco-1979:s6 | 6 / 4 / – | RANKING | Approval sections beat the penalty sections | Learn weights from more questions |
| Q022: Can officials enter and inspect my building, and at what times? | sbco-1979:s11 | kbtpr-2002:reg3-2.12.2 | 13 / 3 / – | FUSION | Only word search knew the inspection section | Let one strong list keep its first results |
| Q028: Can I change my residential plot on a main road to commercial use? | kbtpr-2002:reg18-4.2.1 | kbtpr-2002:reg18-4.3.1 | 8 / 4 / 18 | RANKING | Several rules on change of use, and the labelled ones came later | Group the rules of one chapter |
| Q029: Is the 22 January 2019 court ban on changing land use in Karachi still in force? | fcc-c-p-l-a-815-k-of-2016:* | kbtpr-2002:reg18-4.2.1 | 17 / – / 11 | SOURCE_TYPE | Judgments are ranked down, but the question is about a court order | Do not rank judgments down when the question names a court |
| Q043: Which land use rules apply to a plot in Clifton? | cantonments-1924:s178-AA | kbtpr-2002:reg18-4.3.1 | – / – / – | AUTHORITY | Clifton has two authorities. The provincial rules came first | Search each possible authority on its own |
| Q053: landlord says leave by friday or he will change the locks. can he do that | srpo-1979:s13 | srpo-1979:s15 | 14 / 8 / – | TERMS | No term for changed locks | Add terms for eviction without an order |
| Q067: Can a retired or widowed landlord get a house back faster? | srpo-1979:s14 | specific-relief-1877:s10 | 6 / 14 / 4 | TERMS | "Get back" was read as recovery of possession | Prefer the tenancy reading when a landlord is named |
| Q074: How is an eviction order carried out if the tenant will not leave? | srpo-1979:s22 | srpo-1979:s15 | – / – / 16 | RANKING | Eviction grounds beat the short section on enforcement | Better model or learned weights |
| Q084: seller took token money now refuses to sell, can i force him | specific-relief-1877:s12 | tpa-1882:s55 | 8 / 10 / 9 | RANKING | Sale sections beat specific performance | Learn weights from more questions |
| Q086: The seller sold the same house to someone else after taking my advance. Who has the better right? | specific-relief-1877:s27 | tpa-1882:s55 | – / 14 / – | TERMS | Second sale after an agreement was not recognised | Add the case of a second buyer after an agreement |
| Q091: How much stamp duty is due on a sale deed in Karachi this year? | stamp-sindh:schedule-i.23 | stamp-1899:s4 | 14 / 9 / – | TABLE | The rate is in a schedule row with few words | Index schedule rows with the name of the deed |
| Q102: کیا صرف اسٹامپ پیپر پر لکھے معاہدے سے مکان میرے نام ہو جاتا ہے؟ | tpa-1882:s54 | specific-relief-1877:s12 | – / – / – | LANGUAGE | Urdu: only the agreement was recognised, not registration | Larger multilingual model |
| Q116: I bought a house in my brother's name with my own money. Can I claim it back? | benami-2017:s3 | benami-2017:s5 | 6 / 6 / 14 | RANKING | Neighbouring sections of the same Act came first | Show the whole short Act |
| Q119: There are two deeds for the same plot, one registered and one not. Which one wins? | registration-sindh:s50 | registration-1908:s17 | 6 / 1 / 9 | FUSION | Word search had it first, meaning search did not | Let one strong list keep its first results |
| Q122: کیا فرد یا میوٹیشن ملکیت کا مکمل ثبوت ہے؟ | land-revenue-1967:s52 | bogus-entries-2009:s2 | 16 / 11 / – | LANGUAGE | Urdu: evidence value of a record was not recognised | Larger multilingual model |
| Q126: My father died before my grandfather. Do I get a share? | mflo-1961:s4 | succession-1925:s44 | 10 / 6 / – | TERMS | A grandchild's share was not recognised | Add terms for grandchildren |
| Q131: Do I need a succession certificate to transfer a house? | succession-1925:s370 | sindh-succession-2021:s3 | 8 / 10 / 10 | OTHER_LAW | The newer Sindh Act came first. It may be as good an answer | Have a lawyer review the label |
| Q138: How is a Christian owner's house divided if there is no will? | succession-1925:s33 | succession-1925:s54 | 6 / 3 / 8 | FUSION | Neighbouring sections on intestate shares came first | Show the whole chapter |
| Q142: I was thrown out of my house without a court order. How do I get back in? | specific-relief-1877:s9 | illegal-dispossession-2005:s7 | 8 / 14 / – | OTHER_LAW | The Illegal Dispossession Act came first. It may be as good an answer | Have a lawyer review the label |
| Q151: How long do I have to sue to recover my land? | limitation-1908:first-schedule.142 | specific-relief-1877:s10 | 17 / – / – | TABLE | The time limit is a table row with few words | Index rows with the kind of case |
| Q153: Someone used my fake signature on a transfer paper. What offence is it? | ppc-1860:s463 | ppc-1860:s468 | 9 / 3 / 2 | RANKING | Neighbouring forgery sections came first | Show neighbouring offences together |
| Q182: society allotted my plot to someone else, what now | sindh-coop-2020:s73 | sindh-coop-2020:s32 | 8 / 4 / – | RANKING | Membership sections beat the dispute section | Learn weights from more questions |
| Q183: My society dispute started in 2015. Does the 1925 Act or the 2020 Act apply? | sindh-coop-2020:s119 | sindh-coop-1925:s54 | 7 / – / 3 | RANKING | The old Act came first, the repeal section seventh | Always add the repeal section when two Acts are named |
| Q198: Can I use the consumer court and complain to SBCA at the same time? | consumer-2014:s3 | consumer-2014:s32 | – / – / – | TERMS | "In addition to other law" was not recognised | Add terms for parallel remedies |
| Q199: Who approves a building plan in a Karachi cantonment? | cantonments-1924:s178-A | sbco-1979:s6 | – / – / – | AUTHORITY | The provincial building law came first for a cantonment | Rank by the authority of the place |
| Q201: How many floors can I build on a 500 square yard house plot in DHA Karachi? | dha-bctp-2020:reg4.1 | dha-bctp-2020:reg1.1 | – / – / – | TABLE | The number of floors is in a table with few words | Index table rows |
| Q202: Can I run an office from my DHA house? | dha-bctp-2020:reg4.14 | dha-hiba:p4 | – / – / 6 | SOURCE_TYPE | DHA forms beat DHA building rules | Rank forms below rules |
| Q203: Kya hamari katchi abadi regularize ho sakti hai? | katchi-abadis-1987:s19 | katchi-regulations-1993:reg5 | 10 / 9 / 16 | RANKING | Regulations beat the section of the Act | Learn weights from more questions |
| Q204: Can a goth resident get ownership papers? | goth-abad-1987:s3 | goth-abad-rules-2008:r7 | 7 / 2 / – | RANKING | Rules beat the section of the Act | Learn weights from more questions |
| Q207: My plot is in an MDA scheme. Which law controls it? | malir-da-1993:* | cpc-1908:oXXI.r54 | 10 / 8 / – | TERMS | "MDA" is not in the list of short names | Add names of authorities |
| R201: My landlord wants me to leave my apartment immediately. | srpo-1979:s13 | srpo-1979:s15 | 12 / 10 / – | RANKING | Grounds of eviction beat the section that forbids it | Always add section 13 with sections 14 and 15 |

**Example: wrong authority.** "Who approves a building plan in a Karachi cantonment?" expects section 178-A of the Cantonments Act, 1924. The first result is section 6 of the Sindh Buildings Control Ordinance (score 0.168), and the status is `RELEVANT_EVIDENCE_FOUND`. The search saw the word "cantonment" but only preferred that area. This is the most dangerous kind of failure, because the result looks right.

**Example: joining.** "There are two deeds for the same plot, one registered and one not" expects section 50 of the Registration Act. Word search had it first and meaning search ninth. The joined list puts it sixth (0.163 against 0.189 for the first).

**Example: table.** "How many floors can I build on a 500 square yard house plot in DHA Karachi?" expects a table in regulation 4.1. Neither search finds it, because a table row has hardly any words.
