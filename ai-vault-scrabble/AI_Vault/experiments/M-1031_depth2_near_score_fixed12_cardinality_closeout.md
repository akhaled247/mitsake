# M-1031 closeout — near-score admission (matched fixed-12 cardinality)

**Status:** GATES_FAILED / SCOPED REVERT  
**Date:** 2026-12-13  
**Fixtures:** 103110007–103110117 (fresh cohort)  
**Official seeds:** none (**20301475** unchanged)

## Mechanism (reverted)

Opt-in `equity_score_union_near_score_top12` vs matched-work control `equity_score_union_fixed12` (union merge truncated to **12** roots). Shared serial **12×64** spread court, `depth2_inner_eval=score`. Distinct from invalid-equal-work M-1030 (**103010xxx**).

## Results

| Metric | Value | Gate |
| --- | --- | --- |
| Support differs | **4/12** | ≥6 **fail** |
| Root action change | **0/12** | ≥3 **fail** |
| Mean held-out spread regret reduction | **0.0** | ≥0.25 **fail** |
| Root wall geomean ratio | **0.959** | ≤1.35 pass |
| Root wall worst ratio | **1.007** | ≤2.0 pass |
| Completed depth-2 trials / arm | **768/768** all positions | integrity (see note) |

**Work note:** Pre-execute ranking diagnostic shows **12/12** support width for both arms on every fixture. Execute recorded `depth2_trials_full=768` with no cap hits or depth-1 fallback on all **24** arm runs. Native `depth2_candidate_root_ids` / visit vectors were **not** wired for the new pools (empty telemetry); the preregistered `fixed_completed_work_all_arms` gate therefore reported **fail** despite matched trial totals.

**Diagnostic:** Raw union width on this cohort remained **12–19** roots; fixed-12 control truncates by equity. Near-score widening changed support on only **4** fixtures and never changed depth-2 selected actions vs fixed-12 control.

## Disposition

Ranking hunks in `search.rs` / `agents.py` **scoped-reverted** post-screen. Retain prereg, runner `mitsake/scripts/m1031_depth2_near_score_fixed12_cardinality_local_screen.py`, profile `M-1031_profile.json`, and this closeout. **No** default/champion/Macondo claim.

## Next step

Near-score admission does not transfer root actions even under fair **12×64** work. Select a distinct mechanism (trial budget, inner eval, or belief) rather than retuning **103110xxx** or **103010xxx** admission rules without a new prereg.