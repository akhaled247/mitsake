---
title: Current state (ENABLE legacy)
audience: agent
agent_load: skip
---

# Current state

Updated: 2026-10-14 — session 34. EX-035 **INCONCLUSIVE** (D-035): frozen score filter on held-out seeds, mean **−0.112**, 95% CI **−0.444 to 0.118**, 232 positions, 10 games. Not adopted. Not a win rate. Defaults unchanged: depth 1, legacy, max_score, floor off, flip off, `decision_trace` off, `pair_trial_samples` false, `isolated_trial_sampling` false, candidates 6, trials 4.

Success level: **2, correct foundation**. Level 3 not met (SearchAgent still below HeuristicAgent on ENABLE).

## What runs

- `scrabble_engine` 0.1.0, Python 3.13.14, ENABLE lexicon.
- **Browser UI:** removed (R1-0b, D-R1-1). CLI + `match_eval` only.
- Search: default opponent reply = **max immediate score** (`reply_eval="max_score"`). Optional **`max_equity`** (EX-012 treatment, not default).
- Search rollout on max_score path: default **`legacy`** (`score − reply + leave`). Optional **`equity_minus_reply_score`** (EX-013, not default) and **`root_playout_spread`** (EX-014, not default).
- Optional **`rollout_depth=2`** (not default): `move.score − reply_score + counter_score + leave₂`, soft cap 2500 ms. Reply and counter use **`generate_plays_best`** (native when `SCRABBLE_NATIVE=1`). EX-018 profile ratio **1.025**. EX-019 match at that cap exceeded 1200 s combined. Champion default unchanged.
- **Optional native:** `SCRABBLE_NATIVE=1` for `generate_plays_max_score` and `generate_plays_best`. Equity reply still uses Python `generate_plays`. Root generation stays Python.

## Tests

Session 28: `python -m pytest --tb=line --override-ini addopts= -q` exited 0 (203 passed, 2 skipped, 94.23 s). `SCRABBLE_NATIVE=1` exited 0 (203 passed, 2 skipped, 89.29 s). Adds the EX-028 rank statistics (`tests/test_ex028_reply_calibration.py`). Opt-in decision traces remain in `tests/test_decision_trace.py`. Session 23 was 171 collected. Adds `generate_plays_best` parity (`tests/test_best_play.py`). Session 21 added opt-in depth-2 (`tests/test_depth2_rollout.py`). B-003's detector (`test_exact_solver_selects_the_better_pass`) is still in the suite. An independent minimax matches `solve_exact` on the hook, the pass witness, and the loose-cutoff endgame (`tests/test_endgame_oracle.py`).

Blank plays are compared to a window enumerator and to hand scores (`tests/test_blank_movegen.py`). Native max-score matches that Python summary on those fixtures. The native trie follows the `Lexicon` object (B-002).

`play_match` guard stays at 120 (D-014). `turn_limit` is excluded from match aggregates. `match_eval` records `movegen_backend` and will not overwrite an existing JSON file unless `--overwrite`.

## Rules compliance (2026-10-11)

Full audit: `AI_Vault/RULES_COMPLIANCE_AUDIT_2026-10-11.md`. Core WESPA mechanics (board, scoring, exchange, six zeros, `wespa_double` / `transfer`) traced and tested on **ENABLE**. **Not** CSW24-compliant; **not** tournament-ready (no challenge, clock, resignation). One regression test added: rejected plays leave state unchanged.

## Strength (EX-013, 40 games, seed 20261010, 6×4, max_score reply)

| Search vs Heuristic | W–D–L | Score-rate | Mean spread | Paired Δ (vs control) |
| --- | --- | --- | --- | --- |
| Control (`legacy` rollout) | 17–0–23 | 0.425 | −30.95 | — |
| Treatment (`equity_minus_reply_score`) | 18–0–22 | 0.450 | −28.83 | **+2.13** (95% CI −5.3 to +9.6) |

**Default unchanged** (`legacy` rollout). See `EX-013_rollout_equity_utility_results.md`. EX-012 (reply model) remains separate: inconclusive +10.15 paired Δ.

Session 9 reference (20 games): search vs heuristic 9–0–11.

## Search objective (session 13)

Full accounting: `SEARCH_OBJECTIVE_AUDIT_2026-10-12.md`. Defaults are still `reply_eval="max_score"` and `rollout_utility="legacy"`. Root order is `equity`, then `score`, then `tie_key`. Legacy trial value is `score − reply_score + leave` (exposure omitted). `equity_minus_reply_score` is `equity − reply_score`. `max_equity` ignores `rollout_utility` and uses `equity(our) − equity(reply)`. Those quantities are not added together. Exact endgame, when eligible, replaces the rollout and returns a move; it does not blend utilities.

**B-003 (fixed 2026-10-12):** `_legal_actions` appends `pass_move()` after the generated plays. On the witness (scores 10–5, five scoreless turns, racks `AQ` / `S`, `CAT` on the board) `solve_exact` returns a pass and spread −5. The six-tile cap is unchanged.

**Endgame table (session 15):** cutoff values are still stored with no bound flag (D-015). Full minimax matched the root on the checked positions, including one line that cuts off at 19 against a true value of 5. A shared `memo` used to ignore `root_player` and the lexicon; the key now includes both, via `cache_token()` for the lexicon. **B-004:** native trie and cross-mask caches no longer use `id()` or `(name, path)`. No strength match was run. EX-013 artifacts and conclusions are unchanged. The 2026-10-13 addendum is in `SEARCH_OBJECTIVE_AUDIT_2026-10-12.md`.

`root_playout_spread` scores a root go-out, when the bag is empty and the sample is the whole opponent rack, as `move.score + 2 * face value`, and it skips the reply. Every other trial stays on `legacy`. Exact endgame still replaces the rollout at ≤6 combined tiles, so the audit fixture (legacy 2, apply difference 22) is not a `SearchAgent` decision while exact endgame is on. EX-014 vs heuristic, 40 pairs, native: paired mean **+0.10**, 95% CI **−0.096 to +0.296**, 1 game changed. Inconclusive. D-016 keeps the default at `legacy`. See `experiments/EX-014_root_playout_spread_results.md`.

## Not done

Challenge mode (needs a 3.10.13 penalty choice). Clock, overtime, resignation. CSW file (not vendored). HY-016 depth-2 is opt-in; EX-018 cleared the three-fixture cost gate, EX-019’s 40-game match was **invalid** on wall time, and EX-020’s prefix does not authorize another 40-game run at cap 2500. Browser QA. Landing copy (session 35, 2026-10-16) names ENABLE and localhost and drops the post-game blunder review. Static page tests passed; a browser was not opened. Default-on native. Uncommitted web/analysis files remain in the tree. Champion record: `CHAMPION_REGISTRY.md`. Next hypotheses: `HYPOTHESIS_BACKLOG.md`.

## Current NWL23 research route (2026-11-19; authoritative over legacy ENABLE summary)

Champion remains `champion-guarded-legacy-depth1`; defaults and promotion court unchanged; next Macondo seed 20296938. M738 Tier 1 passed 16 tests and Tier 2 root 7380021 passed exact feasibility/parity (8 worlds; 34,160 expansions; 29.703s; no values retained). The M738 source frame 7380201-7381400 was retired after the one-shot collector exceeded its per-stratum quota contract; 623 event rows retained, no public roots/pilot/exact values. No Macondo seeds used. M738 did not evaluate its decision mechanism, so Search family streak remains 2. See `experiments/M-738_disposition.md` and `session_checkpoints/2026-11-19-m738-disposition-m739-route.md`.

M739 is selected, not yet preregistered: cross-fitted conditional opponent move-choice under sampled racks (Opponent action/reply policy family), from `experiments/M-739_post_disposition_three_family_slate.md`. The external transfer audit is `experiments/M-739_external_research_transfer.md`. Next: formalize a leakage-safe model and seed-free legal-action/calibration fixture; no historical data or M738 source events may be reused.



## Current NWL23 mission state (2026-11-19; M739 disposed)

Champion `champion-guarded-legacy-depth1` and production defaults remain unchanged. M739's conditional-choice model failed its preregistered development advancement gate (-0.45495 nats/choice); confirmation was not collected. Used source seeds 20297000-20297039 and unused confirmation proposal 20297040-20297079 are retired. No strength inference. Current selected route is M740 fresh MAP-Elites champion-action counterexample discovery with a quota-bounded collector; M738 and M739 data are prohibited. See `AGENT_CURRENT.md` and the M739 disposition checkpoint.


## Current NWL23 mission state (2026-11-19; M740 disposed / M741 preregistered)

Champion `champion-guarded-legacy-depth1`, production defaults, official Macondo ladder, and promotion criteria are unchanged. M740's single fixture seed 7400001 produced no eligible low-bag root; no exact values or source roots were generated. Retire 7400001 with no replacement; source frame 7400201-7401400 remains unused/unreserved. This infrastructure-only failure does not change the family streak. M741 is preregistered in Compute allocation: test event-keyed common-random-world coupling using deterministic exact fixtures. No source or Macondo seeds are reserved. See `AGENT_CURRENT.md` and the M740/M741 checkpoint.


**M741 progress (2026-11-19):** Event-key primitive tests pass 10/10; full Tier1 remains open pending deterministic NWL23 fixtures and exact hidden-world marginal checks. No rollout metrics, source freeze, or seeds. See amendment01 and `M-741_tier1_validation.json`.


## Current NWL23 mission state (2026-11-19; M742 disposed / M743 preregistered)

Champion `champion-guarded-legacy-depth1`, production defaults, official Macondo ladder, and promotion gates remain unchanged. M742's exact generic scenario-tree solver passed Tier 1, but the frozen legal NWL23 feasibility worker exceeded the 20-second parent cap without diagnostics; bottleneck unknown, no unchanged retry. M742 used no Macondo seeds and makes no strength claim. Search-family streak is 1. The M743 three-family slate selected Evaluation; before preregistration, source review narrowed it to calibrating the existing margin/tiles win-probability surface (current fixed probit scale/tempo) on fresh Macondo-simming outcomes. M743 is preregistered: 100 seat-swap seed clusters 20297080-20297179 are reserved for train/validation/sealed predictive test only, not a strength panel. No implementation/data run yet. Next implement and freeze collector/fitter/analyzer, then use only the reserved block. See `AGENT_CURRENT.md`, M742 disposition, and M743 preregistration/correction.


**M742/M743 route (2026-11-19):** EX-242 ruled out a near-identical shared-UCB MCTS screen. M742's exact synthetic tier passed, but its legal Scrabble adapter exceeded the parent resource cap with no report; close it as feasibility failure. M743 now preregisters a three-parameter margin/tiles probit calibration using fresh seat-swapped Macondo outcomes and a sealed seed-cluster test. No engine integration or strength claim until a separate preregistration. No champion/default/EX-182 changes.
