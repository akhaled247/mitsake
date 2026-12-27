# Terminal rollout (bag 1–6 + bag-empty 7–14): 15 completed clusters and pooled 25-cluster view

**Stage:** exploration / mechanism development. Fresh local diagnostic seeds only;
no official seeds; no default change; no strength claim.

## Follow-up cohort (15 completed clusters)

The planned 20-cluster fresh-local follow-up (`seeds 939000001–939000020`) hit the
600 s harness command timeout after 15 clusters completed; the last five
clusters' partial progress is preserved separately and **excluded** from all
estimates. The completed-cohort artifact is
`TERMINAL_ROLLOUT_BAG0_PANEL_DEV_15_2026-12-27.json`.

| Metric | Control | Candidate |
|---|---:|---:|
| Match-point rate | 0.3167 | 0.3667 |
| Paired ΔMP | — | **+0.0500**, 95% CI `[-0.0333, +0.1500]` |
| Mean spread | -20.60 | -16.53 |
| Paired Δspread | — | **+4.07**, 95% CI `[-6.83, +14.70]` |
| Mean Search rollout time / pair | 1,559.3 ms | 3,611.1 ms |
| Terminal-rollout active decisions | — | 63 |
| Terminal-rollout completed worlds | — | 412 |
| Terminal-rollout fallbacks | — | 0 |
| Max decision-deadline overrun | 0.0 ms | 0.0 ms |

Per-cluster Δspread: 8 positive, 6 negative, 1 zero. ΔMP: two +0.5 clusters,
one -0.25 cluster, twelve zero.

## Pooled local diagnostic view (25 clusters total)

Combining this 15-cluster cohort with the earlier independent 10-cluster cohort
(`seeds 937000001–937000010`, identical mechanism/config) gives 25 fresh local
diagnostic clusters:

- **Paired ΔMP +0.0300**, bootstrap 95% CI `[-0.0500, +0.1100]`
- **Paired Δspread +14.52**, bootstrap 95% CI `[-0.42, +32.00]`
- Control MP `0.3300` vs candidate `0.3600`; control spread `-22.40` vs
  candidate `-7.88`
- Per-cluster Δspread: 13 positive, 11 negative, 1 zero

Both cohorts used the same fresh-local Macondo protocol: `macondo-zig-auto`
Zig v1.0.8 + NWL23 with `macondo-tf` movetime 2,000 ms, seat-swap pairs,
preserved racks, 2,000 ms Search deadline, 20 ms reserve, candidate opt-in
`terminal_rollout_eval` with bag 1–6 14 worlds and bag-empty 7–14 1 world.

## Disposition

The mechanism is active and clock-safe across both cohorts (63/412 and
40/223 activation/worlds, zero fallbacks and zero deadline overruns), and its
pooled point estimates are mildly positive (MP +0.03, spread +14.5). However,
neither the 15-cluster nor pooled 25-cluster 95% interval excludes zero, and the
second cohort's spread effect fell from +30.2 to +4.1. This is not clear external
evidence and does not justify promotion, official seed reservation, default
changes, or a confirmation route. Retain the opt-in implementation with default
`terminal_rollout_eval=False`; the bag-empty extension and wider candidate
slates remain exploratory.
