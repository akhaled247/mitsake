# Adversarial bagless response planning: 60-cluster fresh-local replication

**Status: REPLICATION FAILED PRE-DECLARED MP CRITERION / CLOSED for external
advancement.** Exploration/mechanism-development evidence only; fresh local
diagnostic seeds; no official seeds, default change, promotion, or strength
claim.

## Predeclared protocol

Protocol fixed before outcomes in
`ADVERSARIAL_RESPONSE_PLANNING_REPLICATION_PREREG_2026-12-27.md`:
- Bag-empty-only adversarial response planning (max bag 0, bagless total tiles
  7–14, top-6 equity candidates, top-3 opponent static-equity replies,
  worst-case minimum terminal spread; bag 1–6 rollout disabled).
- Champion control; pinned Macondo Zig v1.0.8 + NWL23 `macondo-zig-auto` with
  `macondo-tf` 2,000 ms; 2,000 ms Search deadline, 20 ms reserve, seat-swap
  pairs, preserved racks, two workers.
- `60` fresh local clusters, seeds `951000001–951000060`, six sub-600 s
  10-cluster batches.
- Advancement criterion: pooled cluster-bootstrap 95% CI lower bound > 0 for
  paired ΔMP, with zero deadline overruns.

## Results

### Batches (10 clusters each)

| Batch | Seeds | ΔMP | 95% CI | Δspread | 95% CI |
|---|---|---:|---|---:|---|
| 1 | 951000001–10 | -0.1000 | `[-0.2500, 0.0000]` | -10.35 | `[-21.10, -0.25]` |
| 2 | 951000011–20 | +0.0500 | `[-0.1500, +0.2500]` | +10.55 | `[-12.05, +32.90]` |
| 3 | 951000021–30 | +0.0250 | `[-0.1250, +0.1750]` | -7.25 | `[-40.05, +25.80]` |
| 4 | 951000031–40 | -0.0500 | `[-0.1500, 0.0000]` | -6.20 | `[-26.75, +5.95]` |
| 5 | 951000041–50 | +0.0500 | `[0.0000, +0.1500]` | +10.85 | `[-1.20, +28.35]` |
| 6 | 951000051–60 | -0.0500 | `[-0.1500, 0.0000]` | +3.45 | `[-6.35, +13.40]` |

### Pooled 60-cluster result

| Metric | Control | Candidate |
|---|---:|---:|
| Match-point rate | 0.3500 | 0.3375 |
| Paired ΔMP | — | **-0.0125**, 95% CI `[-0.0708, +0.0458]` |
| Mean spread | -22.292 | -22.117 |
| Paired Δspread | — | **+0.175**, 95% CI `[-8.367, +8.583]` |
| Search rollout ms / two-game pair | 1,745.6 | 1,860.8 |
| Terminal-response active decisions | — | 128 |
| Completed worlds / fallbacks | — | 125 / 3 |
| Max decision-deadline overrun | 0.0 ms | 0.0 ms |

Per-cluster ΔMP: 6 positive, 7 negative, 47 zero. Δspread: 32 positive, 20
negative, 8 zero. The previous 20-cluster point estimate (+0.075) did not
replicate; pooled ΔMP is slightly negative and the CI crosses zero widely.
Activation and clock safety remain confirmed (128 decisions, zero overruns).

## Disposition

The predeclared MP advancement criterion fails. Close adversarial response
planning for external advancement; retain the opt-in implementation with
`terminal_rollout_eval=False` and no default change. The earlier 20-cluster
positive point estimate was not robust; no official confirmation, seed
reservation, or promotion follows.

## Artifacts

- `ADVERSARIAL_RESPONSE_PLANNING_REPLICATION_60_2026-12-27.json`
- `ADVERSARIAL_RESPONSE_PLANNING_REPLICATION_PREREG_2026-12-27.md`
- `ADVERSARIAL_RESPONSE_PLANNING_PANEL_20_2026-12-27.json`
