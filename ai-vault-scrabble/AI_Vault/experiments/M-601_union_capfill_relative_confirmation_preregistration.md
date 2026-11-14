# M601 preregistration: union-root cap-fill relative confirmation

**Date:** 2026-11-14. **Class:** independent 20-pair EX-182 relative-strength confirmation. No automatic adoption or default change.

## Hypothesis

Under the same EX-182 maximum rollout cap, balanced deadline-fill over the current broad `equity_score_union` roots improves general spread against Macondo SIMMING_BOT by spending time the control often leaves unused, without changing candidate membership or order. M600 passed the registered mechanism gates (+244.5% full trials/decision, +24.6% rollout time, median visit range 1) but its five-pair difference was mixed and negative (-18.4). The strength hypothesis remains unconfirmed.

## Frozen design

Use fresh paired NWL23 seeds **20270308 through 20270327**, 20 games per arm. Control: `equity_score_union`. Treatment: `equity_score_union_capfill`. Pinned Macondo v0.13.9 `SIMMING_BOT`, 24-second helper timeout and one helper thread. Both arms use the exact EX-182 Rust court: depth 2, 1200ms rollout cap, 12 configured candidates, eight base trials, score inner evaluation, max-score reply, legacy transition/utility, uniform rack model/allocation, spread objective, exact-endgame threshold 6, and the current score-sacrifice guard. No total-decision deadline, reserve, cooperative-movegen override, or other policy difference. Arms run sequentially with common seeds, no retries/replacements, four-hour combined wall cap.

## Primary outcome and falsification

Primary is paired treatment-minus-control `spread_search` by seed. Compute a two-sided paired t 95% interval with df=19. Comparative evidence requires mean >= **+8 spread points** and lower endpoint >0. An upper endpoint <0 is evidence against superiority; otherwise classify as inconclusive. Report W/D/L, arm means and intervals, all 20 paired differences, work and exact-endgame timing. No pooling with M597–M600.

Require all 40 games terminal on exact shared seeds, zero truncations/helper/illegal/court/log failures, and all frozen hashes matching before opening any outcome summary. No seed replacements. This is exploratory relative evidence, not an official rung promotion. No candidate default or champion change is authorized by this experiment.

## Reproduction

Run the frozen two-arm runner from `M-601_implementation_freeze.json`; it verifies every frozen hash before collection. Run the analyzer only after both arms complete, then its integrity gate passes.
