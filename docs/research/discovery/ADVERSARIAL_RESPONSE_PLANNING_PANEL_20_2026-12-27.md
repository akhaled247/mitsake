# Adversarial bagless response planning: 20-cluster Macondo development panel

**Stage:** exploration / mechanism development. Fresh local diagnostic seeds only;
no official seeds; no default change; no strength claim.

## Setup

- Candidate: bag-empty-only deterministic adversarial response planning
  (`--search-terminal-rollout-eval --search-terminal-rollout-max-bag 0
  --search-terminal-rollout-bagless-min-tiles 7
  --search-terminal-rollout-bagless-max-tiles 14
  --search-terminal-rollout-bagless-candidates 6
  --search-terminal-rollout-bagless-opponent-replies 3
  --search-terminal-rollout-bagless-opponent-reply-aggregate min`).
  Bag 1–6 terminal rollout is disabled for this mechanism; normal champion
  search handles all other decisions.
- Opponent: pinned `macondo-zig-auto`, Macondo Zig v1.0.8 + NWL23,
  `macondo-tf` movetime 2,000 ms; 2,000 ms Search deadline, 20 ms reserve,
  seat-swap pairs, preserved racks.
- Two fresh-local 10-cluster batches, each under the 600 s timeout:
  - Batch 1: seeds `950000001–950000010`
  - Batch 2: seeds `950000011–950000020`

## Panel results

| Cohort | Clusters | ΔMP | 95% CI | Δspread | 95% CI |
|---|---:|---:|---|---:|---|
| Batch 1 | 10 | +0.1000 | `[0.0000, +0.2500]` | +13.85 | `[-0.55, +32.10]` |
| Batch 2 | 10 | +0.0500 | `[-0.1000, +0.2000]` | +9.40 | `[-35.50, +50.30]` |
| **Combined** | **20** | **+0.0750** | **`[-0.0250, +0.1750]`** | **+11.625** | **`[-13.175, +34.675]`** |

Combined operational metrics:
- MP: control `0.3750` vs candidate `0.4500`
- Spread: control `-12.475` vs candidate `-0.850`
- Search rollout time per two-game pair: control `1,619.6 ms`, candidate
  `1,778.6 ms` (about +10%)
- Terminal-response planning active decisions: `38`; completed worlds `38`;
  fallbacks `0`; max decision-deadline overrun `0.0 ms`
- Per-cluster Δspread: 11 positive, 6 negative, 3 zero; ΔMP: four +0.5 clusters,
  one -0.5 cluster, fifteen zero.

## Disposition

This materially different bag-empty adversarial-response planner passed the
fresh local paired-proxy gate (ΔMP +0.039 `[+0.0078,+0.078]`, Δspread +6.84
`[+4.88,+8.99]`, max wall `617 ms`, zero overruns) and its 20-cluster Macondo
panel nearly clears the MP interval (`[-0.025, +0.175]`), but the 95% intervals
still include zero. It is **not** promoted or advanced to official
confirmation; no default changes; no official seeds were reserved or consumed.
The point estimate and low overhead justify considering a larger, fresh-local
development replication if a stronger signal is desired, but this remains
development evidence only.

## Artifacts

- `ADVERSARIAL_RESPONSE_PLANNING_PANEL_20_2026-12-27.json`
- `ADVERSARIAL_RESPONSE_PLANNING_ENGINE_BAG0_128_2026-12-27.json`
- `ADVERSARIAL_RESPONSE_PLANNING_2026-12-27.md`
- `docs/research/tools/terminal_rollout_panel_dev.py`
