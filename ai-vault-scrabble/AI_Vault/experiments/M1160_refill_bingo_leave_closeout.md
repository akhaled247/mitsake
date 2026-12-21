# M1160: refill-aware bingo value for root leaves

**Status:** COMPLETE / PROXY INCONCLUSIVE / NO ENGINE CHANGE.

The frozen 12-view cohort (six early, six middle, 12 distinct M1126 clusters) passed action and public-inventory checks. Exact batched bingo detection matched full legal generation on all 9 disjoint smoke board/rack pairs. Each view used 16 discovery and 32 held-out common public-refill worlds; runtime was 35.1 seconds.

The challenger `score + KLV2 leave + 50 × post-refill legal-bingo indicator` changed 6/12 selected actions. Held-out mean proxy delta was **+4.40 points**, hierarchical view/world bootstrap 95% CI **[0.00, +11.58]**. Early mean was +1.35 and middle +7.45. It passed the action-count, mean, and phase no-harm screens, but failed the preregistered strict CI-lower-bound-above-zero gate. Do not retune the bingo weight, root set, or thresholds on these views.

No policy or default changed. The proxy omits the opponent reply and uses a fixed bingo bonus, so it is not a win-value or strength estimate. A disjoint-view replication is registered before any integration decision. Artifacts: preregistration, frozen fixtures, runner, and `M1160_refill_bingo_leave_results.json`.
