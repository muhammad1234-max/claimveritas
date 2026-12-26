# English, Urdu, Roman Urdu and spelling

The laws are in English. People ask in English, Urdu, Roman Urdu or a mix, and Roman Urdu has no fixed spelling.

## What was added

* **A general dictionary** of 492 ordinary words and phrases: 224 Roman Urdu, 113 Urdu, 155 English. It has words, not sentences or question patterns. "Kirayedar" gives tenant, "qabza" gives possession.
* **Spelling by sound.** Words are compared by a simple sound key, so makan and makaan, kirayedar and kirayadar, qabza and kabza meet in one entry. Short words are not matched this way, because too many would collide.
* **Language check.** A Roman Urdu question is recognised by its grammar words. An English word that looks the same, such as "sale" or "main", is not taken as Urdu.
* **Negation and numbers stay.** "Nahi" becomes "not", and "240 gaz" becomes "240 square yards".

## Development questions, as unseen

Provision in the first five:

| Language | Questions | Phase 2A | Phase 2B |
|---|---|---|---|
| English | 137 | 48.9% | 62.8% |
| Roman Urdu | 20 | 40.0% | 55.0% |
| Urdu | 10 | 30.0% | 70.0% |

Twenty and ten questions are few. One Urdu question is worth ten points.

## Made-up spelling questions

61 questions on ten situations, each written in English, Roman Urdu with several spellings, Urdu, mixed language and as an incomplete message. **An AI wrote them. No Urdu speaker has checked them, and they are not a validation.** All are about topics that the topic list knows, and they helped to set its weight.

Provision in the first five:

| Search | All (61) | English (10) | Roman Urdu (21) | Urdu (10) | Mixed (10) | Incomplete (10) |
|---|---|---|---|---|---|---|
| Only the words of the question | 33% | 40% | 19% | 20% | 70% | 30% |
| General dictionary | 52% | 50% | 48% | 60% | 60% | 50% |
| Dictionary and topic list | 77% | 70% | 76% | 70% | 100% | 70% |
| **Complete, with reranker** | **79%** | 70% | 86% | 70% | 80% | 80% |
| Phase 2A | 80% | 80% | 76% | 60% | 100% | 90% |
| With a language model plan | Not run | | | | | |

**What this shows.** The dictionary doubles or triples the result for Urdu and Roman Urdu. On topics that the Phase 2A list knows, Phase 2B is about equal to Phase 2A: better for Urdu and Roman Urdu, weaker for mixed and incomplete messages. The gain of Phase 2B is on topics that the list does not know.

## What a person has to check

Someone who writes Roman Urdu every day should read the dictionary and add spellings. It is the file `vocabulary.py`, and no knowledge of programming is needed to correct it. Legal Urdu words such as inteqal, fard, benami or hiba need a second look, because their everyday and legal meanings differ.
