# M-1030 closeout — near-score fixed-12 root admission

**Status:** GATES_FAILED / SCOPED REVERT  
**Date:** 2026-12-13  
**Fixtures:** 103010007–103010117 (fresh cohort)  
**Official seeds:** none (**20301475** unchanged)

## Mechanism (reverted)

Opt-in `candidate_pool=equity_score_union_near_score_top12`: widen score discovery to 18 plays, merge with top-12 equity, compress to **exactly 12** roots by prioritizing the ±15 score band (same constant as opponent counterfactual support in `opponent_belief.py`). Control: `equity_score_union`, shared **12×64 @ 6000 ms** spread court, `depth2_inner_eval=score`.

Distinct from closed inner/reply/clock routes (M-1022–M-1029), pareto/strategic pools, fill12, trial rebalance, and belief wiring.

## Results

| Metric | Value | Gate |
| --- | --- | --- |
| Support differs (treatment vs control) | **11/12** | ≥6 pass |
| Root action change | **0/12** | ≥3 **fail** |
| Mean held-out spread regret reduction | **0.0** | ≥0.25 **fail** |
| Root wall geomean ratio | **0.734** | ≤1.35 pass |
| Root wall worst ratio | **1.010** | ≤2.0 pass |
| Fixed 12-root / 768 trials integrity | **fail** | see note |

**Integrity note:** On this cohort, control `equity_score_union` returned **12–18** unique roots (median >12) while treatment fixed **12** roots; the preregistered equal-work check (`root_id_count==12` and 768 full trials) failed on control arms even though both arms completed without cap hits. Treatment wall CPU ratios <1 are partly from unequal candidate cardinality, not a fair speed win.

**Diagnostic (pre-treatment):** Many legal plays within 15 points of max score were outside the *listed* control union support on several fixtures (e.g. 184 plays on 103010017), confirming tactical-band *omissions* at ranking time; compressing to 12 did not change depth-2 selected actions vs control on any fixture.

## Disposition

Ranking hunks in `search.rs` / `agents.py` **scoped-reverted**. Retain prereg, runner `mitsake/scripts/m1030_depth2_near_score_top12_local_screen.py`, profile `M-1030_profile.json`, and this closeout. **No** default/champion/Macondo claim.

## Next step

Root transfer remains blocked despite support churn: consider **matched-cardinality** courts where both arms evaluate the same root count (e.g. truncate control union to 12 before trials, or paired wider-union work accounting) before another admission rule, or shift to a mechanism that changes **trial budget across existing union roots** without shrinking control work.