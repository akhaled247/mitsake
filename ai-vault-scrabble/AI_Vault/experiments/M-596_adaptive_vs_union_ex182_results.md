# M596 results: adaptive E4+S8 versus current union on EX-182

**Date:** 2026-11-14. **Status:** integrity pass; relative-strength criterion inconclusive; no champion adoption.

## Integrity and frozen design

Twenty paired fresh NWL23 seeds (20270253?20270272), two arms, exact EX-182 Rust court, pinned Macondo v0.13.9 `SIMMING_BOT`. All 17 frozen files matched. Both arms completed 20/20 terminal games on the exact seed set with zero truncations, helper/log failures, illegal actions, or court mismatches. Combined panel time was 1907.1 seconds (runner wall 1914.2 seconds), below the 4-hour cap.

## Primary paired comparison

Treatment-minus-control spread averaged **?40.30**, paired t 95% CI **[?92.39, +11.79]** (df=19); 5 pairs favored treatment, 14 favored control, and 1 tied. The preregistered adoption-evidence rule (mean at least +8 and lower endpoint >0) failed. The CI upper endpoint was not below zero, so the result is **inconclusive**, not a statistically supported relative loss.

Absolute summaries were treatment **+12.15** (95% panel CI [?41.84,+66.14], W?L 10?10) and control **+52.45** ([+2.23,+102.67], 14?6). These do not change M595's official absolute rung clear. M596 used a new seed block and is not pooled with M595.

## Post-hoc work-utilization diagnostic

The panels report **22,172** completed full depth-2 trials over 252 treatment decisions (**87.98/decision**) versus **31,794** over 246 control decisions (**129.24/decision**). Decision-weighted mean search time was **643 ms** for treatment and **783 ms** for control. Treatment emitted 235 candidate-budget records: mean requested calls 97.76, mean completed calls 94.35, mean root count 9.38; 31 records hit the cap. Recorded median/p90 decision time was 628/1249 ms. The control did not emit matching per-root budget records.

This is a post-hoc mechanism clue, not part of the preregistered strength analysis. It is consistent with the fixed 96-call target leaving some available rollout time unused and cannot establish that this caused the spread difference. See [resource audit](M-596_resource_audit.json).

## Decision and next experiment

Do not adopt adaptive E4+S8 or change defaults. The registered candidate has now failed to show relative superiority in M596, following M595's descriptive negative paired mean. Do not repeat this exact package on another unmodified cohort. Keep the implementation opt-in for diagnostic reuse, and investigate whether its compact E4+S8 shortlist discards strong union-only roots or whether candidate-dependent trial allocation spends compute on the wrong roots. The next experiment should separate shortlist displacement from allocation, using fresh public-state fixtures and exact/root-value references before another competitive panel.

## Artifacts

See [preregistration](M-596_adaptive_vs_union_ex182_preregistration.md), [freeze](M-596_implementation_freeze.json), [runner](../../../mitsake/scripts/run_m596_ex182.py), [analyzer](../../../mitsake/scripts/m596_adaptive_vs_union_ex182.py), [integrity audit](M-596_integrity_audit.json), [results JSON](M-596_results.json), [post-hoc resource audit](M-596_resource_audit.json), and control/treatment panel JSON, JSONL, and logs. Reproduce the audit with `mitsake/.venv/Scripts/python.exe mitsake/scripts/m596_adaptive_vs_union_ex182.py`.
