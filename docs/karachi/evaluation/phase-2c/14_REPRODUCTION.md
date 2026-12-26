# How to repeat this

The benchmark files stay in `C:\ClaimVeritas-Evaluation`, outside the repository. The sealed run cannot be repeated by accident: the runner refuses it.

```text
scripts/phase2c_freeze.py create            hash and copy the committed search
scripts/phase2c_freeze.py protocol          seal the protocol
scripts/phase2c_validate.py convert         make the blind file, then: structure, check
scripts/phase2c_map_references.py --lock    map the key and lock it
scripts/phase2c_run.py prepare  --system official      then execute and finish
scripts/phase2c_run.py prepare  --system baseline      then execute and finish
scripts/phase2c_score.py                    all measures
scripts/phase2c_report.py                   private page and integrity record
scripts/phase2c_report.py --checksums       hash all private files
```

Set `LOCAL_DATABASE_URL` to the local database `claimveritas_karachi` in each shell. See `docs/karachi/local-development.md`.

| Item | Value |
|---|---|
| Commit | `4c8e19b15177dfcc9182eb73bfedf61029939f9d` |
| Search settings | `67a7efd076d70437` |
| Comparison settings | `332b9e7b88bbd58b` |
| Freeze record | `12463612b05d1625eecacbc254d1efbb9acaf4b9119ccf31b6692b8977e247d4` |
| Protocol | `9ebca4a700ed7aecfdc9080db9dd462159dbeb297893af6ca39339500d35ed8e` |
| Mapping | `e556848d85b3ee060d6fd7d5c062af05ed7ae66dfc9bb632d080c08679c15623` |
| Results | `892335cb9dff4c0f9d314dba857554347ceaf6336b6b5baa540ad3a31844cf3c` |

Scoring gives the same numbers each time. The tests in `backend/tests/unit/test_phase2c_evaluation.py` use invented laws and questions only.
