# M-1030 preregistration — depth-2 near-score root admission (local screen)

**Experiment ID:** M-1030  
**Date registered:** 2026-12-13 (before execute)  
**Official seeds:** none; pointer remains **20301475** RESERVED_NOT_INVOKED.

## Hypothesis and failure mode

M-1022–M-1029 inner/reply/clock mechanisms activated on most fixtures but changed the selected root action only **0–1/12** positions. A plausible failure mode is **root candidate omission**: high-tactical score lines ranked outside the top-12 score discovery window never enter the `equity_score_union` support, so depth-2 never evaluates them.

**Source for the score band:** opponent counterfactual support uses “within **15** score points of the top play” (`scrabble_engine/opponent_belief.py::_counterfactual_choice_supported`).

**Treatment (opt-in):** `candidate_pool=equity_score_union_near_score_top12` — widen score discovery to **18**, merge with top-12 equity, then compress to exactly **12** roots by prioritizing plays within **15** points of max score before equity back-fill. Control: `equity_score_union`, `depth2_inner_eval=score`; all other knobs frozen to the M-1022 serial **12×64 @ 6000 ms** spread court.

**Distinctness:** not trial rebalance (EX-199), counter search (EX-224), inner `equity_select` (M-1003), empirical win prob, top-4 inner proxies, static-equity inner/reply, symmetric root, reply_eval wiring, belief/posterior draws, pareto/strategic abstraction (M-830/EX-262), or `equity4_score8_fill12` (M-726).

## Fixtures

- Fresh midbag cohort **103010007–103010117** (12 seeds, stride 10); greedy **4** warm-up plies; bag ≥ **7** at decision.
- `search_rng_xor = 0x1030A000`, held-out oracle `held_out_rng_xor = 0x1030B000`, **32** worlds.

## Arms

| Arm | `candidate_pool` | `depth2_inner_eval` |
| --- | --- | --- |
| Control | `equity_score_union` | `score` |
| Treatment | `equity_score_union_near_score_top12` | `score` |

## Gates (prospective)

| Gate | Rule |
| --- | --- |
| Integrity | Repeatable actions; legal moves; **768** full trials/arm; no cap hit or depth-1 fallback |
| Activation | Root support differs control vs treatment on ≥ **6/12** positions |
| Effect | Root action differs on ≥ **3/12** positions |
| Regret | Mean held-out spread regret reduction ≥ **0.25** (32-world shared-rack oracle, same as M-1022) |
| Cost | Root wall geomean ratio ≤ **1.35**; worst position ≤ **2.0** |

## Disposition rules

- **GATES_PASSED:** retain opt-in only; no default/champion/Macondo claim.
- **GATES_FAILED:** scoped revert of `equity_score_union_near_score_top12` ranking hunks in `search.rs` / `agents.py`; keep prereg, runner, profile, closeout.

## Pre-execute diagnostic (seedless, same fixtures)

Before treatment execute, record per-fixture: `union_support_size`, count of legal plays with score within 15 of max but absent from control union support, and whether treatment support differs. Logged in profile appendix `root_support_diagnostic`.