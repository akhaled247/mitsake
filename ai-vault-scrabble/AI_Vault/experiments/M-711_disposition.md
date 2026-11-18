# M711 disposition: batched public one-reply root ranking

**Date:** 2026-11-17. **Primary family:** Search structure and endgame solving (streak 2 after M709; M710 was infrastructure-only). **Disposition:** development infeasible; decision hypothesis unadjudicated. **No strength inference.**

## Integrity and frozen cohort

M711 Tier 1 passed before the source/cohort freeze: focused tests checked exact batched/list-ranker agreement on the fixture, invalid-phase rejection, and the one-root-per-game collection rule. The source freeze is `86bcde641f971b09caef6af718bb806f0ad9ecf754a9a7e3605dc30e609f486f`; the corrected public cohort and split freeze is `9735431f04e97c8c247e4b7cb52453b1ec6b7ad05920d64381c15a45124ace5b`. Cohort hash: `fd9a59bc7110be0ed69fc3792b3a832490ab4812d2ba6270971a7b117577bb00`.

The final collector frame 7110301-7110340 completed all 40 local games and captured 38 eligible public roots, one per game. The initial 7110201-7110240 attempt is retired after its collector protocol defect; it produced no policy values. Public-only split selection froze five roots per split. No opponent rack or bag order was stored. Development selected roots were frozen before any values; no heldout values were opened.

## Development feasibility outcome

The first selected development root (seed 7110305, turn 31; 5 hidden worlds, 66 root plays, public complexity 330) exceeded the combined 100,000 generated-reply cap: the treatment used 70,661 and its independent physical-index oracle used 29,342, total 100,003. It stopped after 5.07 seconds. The runner recorded `oracle_resource_limit`; `complete_roots=0`. No partial policy value was admitted. The preregistered gate requires all five development roots complete before heldout may open, so stop here and leave all five heldout values unopened.

This is an implementation/compute feasibility failure, not evidence for or against the one-reply decision rule. The batch primitive's M710 parity/runtime result remains valid on its registered 16-rack workload, but it did not bring the combined treatment-plus-independent-oracle workload under M711's fixed expansion cap. Do not increase the cap, drop the oracle, replace the root, or retry the selected development/heldout values under this preregistration.

## Seed and promotion disposition

- Retire all local M711 data frames 7110201-7110240 and 7110301-7110340; smoke fixtures 7110991-7111000 are code-only fixtures.
- No Macondo games, labels, or competitive evaluations were used. Next fresh Macondo seed remains 20296618.
- No production/default/champion/EX-182 change. No promotion claim.
- Search-family streak is 2. The next substantive hypothesis must use a different primary family; record a three-family slate before selection.

## Reproduction and artifacts

```powershell
cd C:\GitHub\scrabble\mitsake
.\.venv\Scripts\python.exe -m pytest tests/test_m711_one_reply.py -q
.\.venv\Scripts\python.exe scripts/m711_freeze_v3.py
.\.venv\Scripts\python.exe scripts/m711_freeze_cohort.py
.\.venv\Scripts\python.exe scripts/m711_run.py development
```

The collection, cohort selection, and development runner are one-shot; do not rerun them to create replacement evidence. The result is in `M-711_development_results.json`; preregistration amendments and superseding source/cohort freezes are retained beside it.
