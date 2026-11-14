# M598 results: cap-fill E4+S8 versus union on EX-182

**Date:** 2026-11-14. **Status:** integrity passed; relative comparison inconclusive; cap-fill passed the absolute rung criterion; no adoption or default change.

## Integrity and frozen court

Both arms completed all 20 fresh paired seeds (20270278-20270297): 40/40 terminal games, exact shared seed coverage, no truncations, helper/log/illegal/court failures, or frozen-hash mismatches. The 39-file freeze matched. The arms used the frozen EX-182 settings and pinned Macondo v0.13.9 `SIMMING_BOT`. Combined panel wall time was 2,236.5 seconds (runner wall 2,243.5 seconds), under the four-hour cap.

## Registered relative result

Cap-fill minus `equity_score_union` paired spread averaged **+32.40**; paired t 95% CI (df=19) was **[-39.57, +104.37]**. Eleven pairs favored cap-fill, eight favored union, and one tied. The preregistered relative gate (mean at least +8 and lower CI endpoint above zero) failed. The interval also does not support a relative loss. Classify the comparative result as **inconclusive**; do not adopt cap-fill over union from this evidence.

## Absolute panel criteria

Cap-fill scored mean spread **+95.45**, 95% panel CI **[+38.84, +152.06]**, W/D/L **15/1/4**. It passes the existing absolute `significant_win` rung criterion on this cohort. The union control also passed absolutely: **+63.05**, CI **[+4.73, +121.37]**, W/D/L **12/0/8**. M595's earlier rung clear remains separate; this absolute result does not establish cap-fill's relative superiority or authorize a default change.

## Compute and timing

Cap-fill completed **80,139** full depth-2 trials across 261 search decisions (**307.05/decision**) versus **28,313** across 246 decisions for union (**115.09/decision**), or **2.67x** as many. Recorded rollout elapsed averaged **1,361.9ms/decision** for cap-fill and **1,110.6ms** for union; native search-call means were 1,173.0ms and 1,079.1ms. Native calls exceeded 1,200ms in 246/261 cap-fill decisions and 118/246 union decisions. The cap-fill maximum native call was 1,668.8ms; union's was 2,133.6ms. These are reported as observed timing, not filtered from the analysis.

The treatment followed trajectories with **42.27 seconds** of exact-endgame work (15 solves, 1,801,361 nodes), versus **0.89 seconds** (7 solves, 11,615 nodes) for control. One cap-fill decision on seed 20270294 spent about 30.7 seconds in exact-endgame solving and had 29.4 seconds full-decision wall time; the same fixed exact-endgame threshold applies to both arms, and EX-182 has no total-decision deadline. This single state contributes materially to the observed latency difference and should be included in future compute-budget interpretation.

## Decision and continuation

No relative-adoption evidence was established, so keep champion and production defaults unchanged. Because the paired point estimate remains positive but its interval is wide, a single larger, fresh independent replication may be informative. Any follow-up must pre-register a fixed sample, retain the same paired gate, report exact-endgame and actual-clock use, and make no further unchanged rerun if it remains inconclusive. Do not pool M598 with any other seed block.

## Artifacts

See the [preregistration](M-598_capfill_ex182_relative_confirmation_preregistration.md), [39-file freeze](M-598_implementation_freeze.json), [integrity audit](M-598_integrity_audit.json), [results JSON](M-598_results.json), [resource audit](M-598_resource_audit.json), and raw control/treatment panel JSON, JSONL, and logs. Reproduce with `mitsake/.venv/Scripts/python.exe mitsake/scripts/run_m598_capfill_ex182.py`, then `mitsake/.venv/Scripts/python.exe mitsake/scripts/m598_capfill_ex182_analysis.py` and `mitsake/.venv/Scripts/python.exe mitsake/scripts/m598_resource_audit.py`.
