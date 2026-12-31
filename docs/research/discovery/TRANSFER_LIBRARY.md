# Transfer library (compact index)

Machine-readable canonical rows: `docs/research/discovery/transfer_library.jsonl`
(append-only; one JSON object per line). Retrieve selectively:

```powershell
mitsake\.venv\Scripts\python.exe docs\research\discovery\tools\discovery_tools.py transfer-search --query "ranking selection common random"
```

This layer does not duplicate existing memory. Canonical related records:
- `docs/research/LITERATURE.md` and vault `papers/`, `references/`, `RESEARCH_INDEX.md`;
- vault `CROSS_GAME_INSIGHTS.md` (informal earlier game-transfer table);
- vault `STRENGTH_CROSS_DISCIPLINE_NOTES.md` (working domain notes, historical);
- `docs/research/NEGATIVE_RESULTS.md` and closed experiment artifacts.

## Current entries

| ID | Domain / technique | Verified source (metadata checked 2026-12-26) | Scrabble analog | Status | Tested in |
| --- | --- | --- | --- | --- | --- |
| T01 | Operations research: OCBA / ranking & selection | Chen et al. 2000, DOI `10.1023/A:1008349927281` | Allocate rollout trials across root candidates by gap/variance under the clock | Untested after non-replicating fixed-trial neighbors | M1464, M1465, M-674 |
| T02 | Simulation: common random numbers / paired comparisons | Management Science 41(12), DOI `10.1287/mnsc.41.12.1935` | Share hidden-world draws for root comparison/paired arms | Closed on existing cohorts; reopen only with different pairing scope/mechanism | M1466, M1468, EX-015, EX-016 |
| T03 | Decision theory: value of sample information (EVSI) | Howard 1966, DOI `10.1109/TSSC.1966.300074` | Decide where extra simulation can change the chosen action; stopping/allocation | Untested; exact finite tool available (`evsi`) | — |
| T04 | Decision theory/optimization: lower-tail CVaR | Rockafellar & Uryasev 2000, DOI `10.21314/JOR.2000.038` | Diagnose risk/return trade-offs in root action payoff distributions | Untested; exact finite tool available (`ev`) | — |
| T05 | POMDP / Bayesian belief state | Kaelbling, Littman, Cassandra 1998, DOI `10.1016/S0004-3702(98)00023-X` | Belief over opponent rack/unseen bag; calibration and decision value | Partially evaluated (small-bag exact belief); calibration ≠ strength | M676, M-675 |
| T06 | Imperfect-information search: IS-MCTS/strategy fusion | Cowling, Powley, Whitehouse 2012, DOI `10.1109/TCIAIG.2012.2200894` | Public-consistent world sampling and information-set root action | Partially evaluated; many search variants closed | M-675, M-673, M-674, M1471 |
| T07 | Automated algorithm discovery: FunSearch/AlphaEvolve/ShinkaEvolve methodology | DOI `10.1038/s41586-023-06924-6`; arXiv:2506.13131; arXiv:2509.19349 | Local deterministic search over bounded heuristic/rule families with heldout roots | Investigated; no framework installed | — |
| T08 | Endgame search: proof-number/DFPN and perfect-information limits | Allis et al. 1994 DOI `10.1016/0004-3702(94)90004-3`; Sheppard 2002 DOI `10.1016/S0004-3702(01)00166-7` | Bag-empty exact endgame / bounded proof certificates; verify pass/exchange/score/hidden-info boundaries | Partially evaluated; existing exact endgame threshold 6 | M1464 |
| T09 | Rollout leaf-endgame search and enumerated bag-emptying endgames | Macondo PR #604 (merged 2026-12-05) and PR #625 (merged 2026-12-08), verified GitHub REST API 2026-12-27 | At small bag counts, search/enumerate endgames reached by rollouts instead of static playout; count going-out bonus | Closed/deferred on current champion cohorts; M1484 enumeration feasibility 0/20 within 2,000 ms; M1414/M1475 failures limit feasibility | M1414, M1475, M1438, M1440, M1484 |
| T10 | Compact learned static evaluator / retrieve-rerank self-play policy | Macondo-tf/FastMLBot articles 2025-06-21/2026-10-18; Zeroberry Hasty Briefs 2026-12-22 (external claims, not reproduced) | Train compact value/policy prior on self-play public states, rerank candidates or guide search | Partially evaluated; prior models failed action transfer; M1486 frozen M1373 zero-shot logloss/accuracy signal but Brier gate failed; resource/data authorization required | M1360, M1373, M1379, M1380, M1424-M1426, M1486 |

Each JSONL row holds: `id`, `title`, `domains`, `source`, `original_problem`,
`underlying_structure`, `why_it_works_there`, `scrabble_analog`,
`invalidating_differences`, `proposed_adaptation`, `expected_benefit`,
`failure_modes`, `cheapest_falsification`, `evidence_for_investment`, `status`,
`evaluated_in`. The 10 `transfer.*` field names in `validate-proposal` match the
corresponding row keys.

## Status vocabulary

- `untested` / `untested_after_nonreplicating_neighbors`
- `partially_evaluated` (some diagnostic/tested evidence, no strength claim)
- `closed_on_existing_cohorts` (do not retune/repeat unchanged; reopening needs a
  genuinely different mechanism/representation and fresh development evidence)
- `investigated_not_installed` (methodology extracted only)

## Adding or updating a row

1. Verify the source identity (DOI/arXiv/URL, date, what was actually claimed vs
   reproduced) and record it; never fabricate.
2. Fill all 10 transfer fields, especially `invalidating_differences` and
   `cheapest_falsification` with a numeric threshold/budget.
3. Append one JSON object to `transfer_library.jsonl`; do not rewrite prior rows.
   If an adaptation is tested, add a new row/version or link `evaluated_in` IDs
   with its status and outcome; preserve failures and reopening conditions.
4. Update this table only for new/changed IDs.
5. Prefer existing canonical literature/negative-result records over creating a
   second knowledge store; link them.
