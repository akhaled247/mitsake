# M629 results: action-conditioned one-tile leave posterior

**Disposition:** Development cohort infeasible. Do not collect confirmation. The predictive mechanism is not adjudicated, and the descriptive six-play statistic is not evidence of useful gain or harm.

## Collection and integrity

Development seeds 20270733–20270752 produced 20 complete games and 513 turn records with zero truncated games. The raw panel and turn stream were frozen before scoring in `M-629_development_collection_freeze.json`. Their SHA-256 hashes match the frozen analysis record.

The scorer replayed all 20 games from seed and public move history, checking pre/post boards, scores, rack sizes, bag counts, legal plays, and tile conservation. All Macondo rack labels matched seed-based replay. Search-side racks were not captured in telemetry; the predictor received only the search player's reconstructed `PublicView` and the observed placement. Integrity passed.

## Feasibility result

| Measure | Result | Registered minimum |
| --- | ---: | ---: |
| Complete game groups | 20 | 15 |
| Eligible six-tile plays | 6 | 50 |
| Games containing an eligible play | 4 | 15 |
| Scorer runtime | 56.5 seconds | no separate cap |

The primary cohort-size gate failed on both eligible-play count and game coverage. The preregistered disposition is therefore **cohort infeasibility**, with confirmation block 20270753–20270772 left unspent and retired unused. The scorer's combined status field says `FAIL_DO_NOT_COLLECT_CONFIRMATION`; that is consistent with stopping but does not distinguish a feasibility failure from a predictive-gain failure.

## Descriptive values (not primary inference)

Across the six eligible plays, the equal-game mean log-score gain was -0.7739 nats per play; the four-game bootstrap interval was [-2.1450, -0.0406]. This statistic is far below the preregistered minimum sample and cannot reject or support the posterior hypothesis. It is archived without tuning or follow-up on these seeds.

The one-tile-leave condition was rare in this 20-game Macondo sample. That finding is about the chosen target cohort, not evidence that action-conditioned beliefs are generally uninformative. Do not widen eligibility or change the posterior and rescore these games.

The panel's game spreads and W/D/L were not analyzed as M629 outcomes. This was an offline belief-prediction study, not an equal-compute strength comparison. No production sampling, default, champion, benchmark, or Macondo ladder status changed. M629 advances the Belief-state family streak to 1.

## Artifacts and reproduction

- Preregistration: `M-629_action_conditioned_rack_posterior_preregistration.md`
- Precollection freeze: `M-629_development_freeze.json`
- Raw-output freeze: `M-629_development_collection_freeze.json`
- Panel and turn stream: `bench-external/M-629_action_conditioned_development_20270733_20270752.json` and `_turns.jsonl`
- Analysis: `M-629_action_conditioned_development_20270733_20270752_analysis.json`
- Collector, replay/scorer, freeze tools, and tests: `mitsake/scripts/m629_*.py`, `mitsake/tests/test_m629_action_conditioned_rack_posterior.py`

Focused tests passed before collection:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_m629_action_conditioned_rack_posterior.py -q --tb=short
```

Reproduction is archival only. Do not rerun development seeds or collect the conditional confirmation block.
