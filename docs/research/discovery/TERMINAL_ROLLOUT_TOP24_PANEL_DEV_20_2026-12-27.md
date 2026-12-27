# Top-24 bag-empty terminal-rollout slate: 20-cluster Macondo development panel

**Stage:** exploration / mechanism development. Fresh local diagnostic seeds only;
no official seeds; no default change; no strength claim.

## Setup

- Candidate: champion configuration plus
  `--search-terminal-rollout-eval --search-terminal-rollout-max-bag 6
  --search-terminal-rollout-worlds 14 --search-terminal-rollout-deadline-ms
  1700 --search-terminal-rollout-bagless-min-tiles 7
  --search-terminal-rollout-bagless-max-tiles 14
  --search-terminal-rollout-bagless-candidates 24`.
- Opponent: pinned `macondo-zig-auto`, Macondo Zig v1.0.8 + NWL23,
  `macondo-tf` movetime 2,000 ms; 2,000 ms Search deadline, 20 ms reserve,
  seat-swap pairs, preserved racks.
- Two fresh-local 10-cluster batches, each under the 600 s batch limit:
  - Batch 1: seeds `942000001–942000010`
  - Batch 2: seeds `942000011–942000020`
- Local engine-path validation before the panel had shown top-24 bag-empty slate
  strengthening the fresh proxy result: ΔMP `+0.04297` CI `[+0.01172, +0.08203]`,
  Δspread `+13.453` CI `[+10.844, +16.227]`, max decision wall `893.3 ms`,
  zero overruns.

## Panel results

| Cohort | Clusters | ΔMP | 95% CI | Δspread | 95% CI |
|---|---:|---:|---|---:|---|
| Batch 1 (`942000001–10`) | 10 | -0.0500 | `[-0.2000, +0.1000]` | +3.10 | `[-15.10, +25.00]` |
| Batch 2 (`942000011–20`) | 10 | +0.1500 | `[0.0000, +0.3000]` | +7.35 | `[-14.10, +29.80]` |
| **Combined** | **20** | **+0.0500** | **`[-0.0750, +0.1750]`** | **+5.225** | **`[-9.025, +20.875]`** |

Combined operational metrics:
- MP: control `0.2500` vs candidate `0.3000`
- Spread: control `-38.025` vs candidate `-32.800`
- Search rollout time per two-game pair: control `1,815.7 ms`, candidate
  `3,900.9 ms`
- Terminal-rollout active decisions: `85`; completed worlds `542`; fallbacks `0`
- Max decision-deadline overrun: `0.0 ms`

## Disposition

The 20-cluster top-24 panel is clock-safe and active, but—despite stronger
local-proxy performance than the top-6 slate—it does **not** show a clear
external advantage: combined ΔMP `+0.05` with CI crossing zero, and Δspread
`+5.2` with CI crossing zero. The top-24 bag-empty slate is not advanced to
confirmation or promotion; `terminal_rollout_eval` remains opt-in and
`False` by default. No official seeds were reserved or consumed.

## Artifacts

- `TERMINAL_ROLLOUT_TOP24_PANEL_DEV_20_2026-12-27.json`
- `docs/research/tools/terminal_rollout_panel_dev.py`
- `TERMINAL_ROLLOUT_ENGINE_BAG0_TOP24_128_2026-12-27.json`
