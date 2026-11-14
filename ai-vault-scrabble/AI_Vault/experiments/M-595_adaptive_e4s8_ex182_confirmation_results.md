# M595 results: adaptive E4+S8 on official EX-182

**Date:** 2026-11-14. **Status:** integrity pass; official absolute rung gate passed; champion adoption not authorized by this result.

## Frozen test and integrity

M595 compared `equity4_score8_budget96` with `equity_score_union` on 20 fresh paired NWL23 seeds (20270233?20270252), using the frozen EX-182 Rust court and pinned Macondo v0.13.9 `SIMMING_BOT`. The integrity audit passed all 16 frozen input hashes and both arms passed every registered check: exact seeds, 20/20 terminal games, no truncations, helper failures, illegal actions, court mismatches, or log errors. Combined panel wall time was 1967.5 seconds.

EX-182 caps the rollout search at 1200 ms and does not define a total decision deadline. Full decision wall time therefore exceeded 1200 ms in some decisions due to work outside the capped rollout. The maximum observed full decision wall times were 1984.5 ms (treatment) and 1969.2 ms (control); these are reported, not treated as violations of a court limit that was not configured.

## Registered primary result

Adaptive E4+S8 scored mean spread **+58.4**, with the artifact's 95% interval **[+11.33, +105.47]**, W?L **12?8**. This meets the preregistered `significant_win` rung criterion (mean at least +8 and interval lower endpoint above zero). **Rung 13 is cleared on this tested package under EX-182.** The control independently scored +85.25 [ +24.36, +146.14 ], W?L 13?7, also meeting the same absolute threshold.

## Comparative evidence and adoption

On the paired seeds, treatment-minus-control mean spread was **?26.85** (6 positive, 12 negative, 2 tied pairs). The preregistration designated this contrast descriptive and did not freeze a comparative interval or champion-adoption gate. Do not infer a statistically supported relative loss from this mean alone; equally, this result does not support adopting adaptive E4+S8 over the current union policy. Keep the feature opt-in and preserve current champion/defaults. A separately preregistered fresh-seed paired superiority test is the next decision experiment before any champion adoption review.

Treatment completed 21,646 full depth-2 trials across 233 decisions; control completed 26,900 across 239 decisions. The gate is an absolute rung clear, not proof that the treatment is stronger than control or stronger than every credible opponent. No claim of open-source supremacy follows from M595 alone.

## Artifacts and reproduction

See [preregistration](M-595_adaptive_e4s8_ex182_confirmation_preregistration.md), [implementation freeze](M-595_implementation_freeze.json), [integrity audit](M-595_integrity_audit.json), [analysis output](M-595_results.json), both raw panel JSON/JSONL/log artifacts, and [gate interpretation amendment](M-595_analysis_amendment.json). The frozen commands are in the implementation freeze.
