# M601 results: union-root balanced cap-fill relative confirmation

**Classification:** Integrity passed; preregistered relative superiority not established. No default/champion change.

## Integrity

All 40 games completed on the exact shared seeds 20270308–20270327 against pinned Macondo v0.13.9 SIMMING_BOT. All 67 frozen files matched. Both arms matched EX-182, with zero truncations and no helper, illegal-action, configuration, court, or log failures. The paired t interval was computed only after this audit passed. No earlier seed block was pooled.

## Primary result

Capfill-minus-union paired mean spread was **-25.45**; two-sided paired t95 with df=19 was **[-63.40,+12.50]**. Eight pairs were positive and twelve negative. The registered criterion (mean >=+8 and lower endpoint >0) failed; the upper endpoint remains above zero, so this is **inconclusive**, not supported evidence of loss.

Control was 11-0-9 with mean +27.40 (panel 95% CI [-12.41,+67.21]); treatment was 10-0-10 with mean +1.95 ([-40.42,+44.32]). These arm summaries do not replace the paired primary.

## Compute observations

Treatment completed 80,761 full depth-2 trials over 243 search decisions (**332.35/decision**) versus control 28,856 over 242 (**119.24/decision**), or 2.79x as many. Rollout elapsed was 1228.45ms/decision versus 913.89ms (**+34.4%**). Exact-endgame work was 9 solves/39,746 nodes/2.235s treatment and 7/3,573/0.387s control. These realized compute differences were not used to filter games.

## Decision and next hypothesis

The balanced allocator increases work substantially but does not show comparative strength improvement on the independent cohort. Close unchanged cap-fill as an adoption hypothesis; retain the mode as an opt-in research candidate. The evidence points toward a limitation in the rollout model rather than too few samples: additional samples use the same uniform hidden-rack model and deterministic max-score reply assumption.

Next test a materially different, empirically grounded opponent-response model. M565 independently found that `softmax(static_equity/4)` predicted Macondo SIMMING_BOT plays better than `softmax(score/8)` by +0.483 nats/play (game-cluster CI [+0.301,+0.655]); M570 found that truncating that distribution to K=4 covered only 44.9% of observed choices and K=32 only 77.1%. Preregister M602 to sample the opponent reply from the **full legal-play** static-equity T4 softmax under the same EX-182 cap, first as a five-pair mechanism/harmfulness screen. This is a fresh candidate, not a retest of cap-fill or the earlier top-three `level5_mix` approximation.

Artifacts: M601 preregistration/freeze, integrity audit, paired results JSON, raw panel JSON/JSONL/logs, and seed-ledger snapshot.
