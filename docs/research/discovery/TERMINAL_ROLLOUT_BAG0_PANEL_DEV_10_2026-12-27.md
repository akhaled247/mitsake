# Terminal-rollout evaluator (bag 1–6 + bag-empty 7–14): bounded Macondo development panel

**Stage:** exploration / mechanism development. Fresh local diagnostic seeds only;
no official seeds; no default change; no strength claim.

## Setup

- Fresh local clusters: seeds `937000001–937000010` (10 clusters, 2 seat-swapped
  games/arm/cluster = 20 games/arm).
- Control: champion `SearchAgent` configuration.
- Candidate: same champion configuration plus
  `--search-terminal-rollout-eval --search-terminal-rollout-max-bag 6
  --search-terminal-rollout-worlds 14 --search-terminal-rollout-deadline-ms
  1700 --search-terminal-rollout-bagless-min-tiles 7
  --search-terminal-rollout-bagless-max-tiles 14` (unguarded mean terminal
  spread; bag-empty uses 1 world because the opponent rack is exactly the
  unseen multiset).
- Opponent: pinned `macondo-zig-auto`, Macondo Zig v1.0.8 + NWL23, `macondo-tf`
  SIU movetime 2,000 ms. Seat-swap pairs, preserved racks, two panel workers.

## Results

| Metric | Control | Candidate |
|---|---:|---:|
| Match-point rate | 0.3500 | 0.3500 |
| Paired ΔMP | — | **0.0000**, 95% CI `[-0.1500, +0.1500]` |
| Mean spread (Search minus Macondo) | -25.10 | +5.10 |
| Paired Δspread | — | **+30.20**, 95% CI `[-2.10, +67.35]` |
| Mean Search rollout time / two-game pair | 2,053.8 ms | 4,036.5 ms |
| Search decisions (all games) | 242 | 237 |
| Terminal-rollout active decisions | — | 40 |
| Terminal-rollout completed worlds | — | 223 |
| Terminal-rollout fallbacks | — | 0 |
| Terminal-rollout decision time total | — | 22.902 s |
| Max decision-deadline overrun | 0.0 ms | 0.0 ms |

Per-cluster Δspread: 5 positive, 5 negative (`-16.0, +24.5, +140.5, -3.5,
-11.0, -2.5, +11.5, +69.5, +119.5, -30.5`); ΔMP: one +0.5, one -0.5, eight
0.0. The candidate activated on 40 decisions (about 2/game, up from 0.9/game
for the bag 1–6-only version) and completed all 223 worlds without fallback or
deadline overrun.

## Disposition

The expanded bag-empty window roughly doubles activation and preserves clock
safety. The spread point estimate is large (+30.2) but the 10-cluster CI still
crosses zero, and primary MP is exactly neutral on this bounded cohort. No
promotion, official seed reservation, default change, or strength claim follows;
a larger fresh-local development panel or a stronger evaluator is required
before any confirmation route.

## Artifacts

- `TERMINAL_ROLLOUT_BAG0_PANEL_DEV_10_2026-12-27.json`
- `docs/research/tools/terminal_rollout_panel_dev.py`
- `TERMINAL_ROLLOUT_BAG0_AND_ENGINE_2026-12-27.md`
- `TERMINAL_ROLLOUT_ENGINE_BAG0_128_2026-12-27.json`
