# Area rules

Karachi has several authorities, and a law of one does not bind another. `jurisdiction.py` keeps four kinds of knowledge apart.

| Status | Meaning | Effect |
|---|---|---|
| `USER_DECLARED` | The question names an authority, such as SBCA or a cantonment board | Laws recorded for another area are left out |
| `ESTABLISHED_BY_RECORD` | A checked record, given to the search by the caller | The same |
| `INFERRED_CANDIDATE`, `MULTIPLE_CANDIDATES` | Only a place name, such as Clifton, or two authorities | Nothing is left out. The result asks which authority it is |
| `UNKNOWN` | Nothing in the question | Nothing is left out. Special laws move down |

Nothing assumes that a property is under SBCA.

## When a law is left out

Only when the area is declared or established, and one of these is true:

1. The source registry of Phase 1B records the law for a different special area.
2. The registry records it for Karachi without the cantonments, and the area is a cantonment.
3. The law's own text says so. One case is stored: section 1(3) of the Sindh Condominium Act, 2014 leaves out cantonments. The basis is shown with the result.

A law that the user names is always shown.

The Sindh Rented Premises Ordinance is a doubtful case in cantonments. Its definition of urban area and section 14 of the Sindh Local Government Act point away from them, but no text says it directly. It moves down and stays visible. A lawyer should settle this.

SBCA and the cantonment boards can both matter on DHA land, so naming one does not remove the laws of the others.

## Measured

On 16 made-up questions that name an authority, from [areas.json](../../../../data/karachi/retrieval/challenge/areas.json):

| Search | First-five results from another area | Law of the right area first | In first five |
|---|---|---|---|
| Phase 2A | 1.3% | 16 of 16 | 16 of 16 |
| Phase 2B without area rules | 13.8% | 14 of 16 | 16 of 16 |
| Phase 2B | 0% | 16 of 16 | 16 of 16 |

Read this with care. The same record that rules a law out also decides what counts as another area, so zero is expected by design. The test shows that the rules work, not that the record is right. Phase 2A was already good when the authority is named, because it lowered the score of other areas.

On ordinary development questions the area rules raise the provision in the first five from 52.1% to 55.7% (rank fusion, as unseen).

**What stays open.** Many users will not know their authority. For them the search shows laws of several areas, asks which authority it is, and gives a warning. A map or an official lookup would be needed to do better.
