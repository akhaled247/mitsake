# Paired terminal-rollout evaluator: bounded Macondo development panel

**Stage:** exploration / mechanism development. Fresh local seeds only; no official
seed block reserved or consumed; no default change; no strength claim.

## Setup

- Fresh local diagnostic clusters: seeds `928000001–928000010` (10 clusters, 2
  seat-swapped games per arm per cluster = 20 games/arm; `--seat-swap-pairs
  --preserve-agent-racks`).
- Control: current champion `SearchAgent` configuration (6 candidates × 4
  trials, depth 1, legacy utility, max-score reply, exact endgame ≤6, 2,000 ms
  total decision deadline, 20 ms reserve, cooperative movegen deadline, Rust
  backend).
- Candidate: same configuration plus opt-in
  `--search-terminal-rollout-eval --search-terminal-rollout-max-bag 6
  --search-terminal-rollout-worlds 14 --search-terminal-rollout-deadline-ms
  1700` (unguarded mean-terminal-spread selection; paired public worlds;
  static-equity settlement continuation).
- Opponent: pinned `macondo-zig-auto`, Macondo Zig v1.0.8 + NWL23,
  `macondo-tf` SIU movetime 2,000 ms; same hardware/worker rules for both arms.
- Two worker processes, five clusters per chunk; focused tests passed before the
  panel and a 2-game candidate smoke completed with zero overrun.

## Results

| Metric | Control | Candidate |
|---|---:|---:|
| Match-point rate | 0.3000 | 0.3000 |
| Paired ΔMP | — | **0.0000**, 95% CI `[-0.1500, +0.1500]` |
| Mean spread (search minus opponent) | -19.95 | -4.15 |
| Paired Δspread | — | **+15.80**, 95% CI `[-3.70, +38.15]` |
| Mean Search rollout time / two-game pair | 1,601.5 ms | 3,924.6 ms |
| Search decisions (all games) | 235 | 245 |
| Terminal-rollout active decisions | — | 18 |
| Terminal-rollout completed worlds | — | 223 |
| Terminal-rollout fallbacks | — | 0 |
| Terminal-rollout decision time total | — | 22.432 s |
| Max decision-deadline overrun | 0.0 ms | 0.0 ms |

Per-cluster Δspread directions: 6 positive, 4 negative (one seed +0.5 MP, one
seed -0.5 MP, eight even), so the positive spread point estimate is not driven
only by a single cluster, but MP is exactly balanced and the bounded panel is
underpowered.

## Disposition

The bounded panel confirms activation and clock safety: terminal rollout fired
on 18/245 candidate decisions (about 0.9 decisions/game, as expected in the
bag 1–6 window), completed 223 paired worlds with zero fallbacks, and respected
the 2,000 ms deadline with zero overruns. However, it does **not** establish a
competitive advantage: MP delta is 0 with a wide CI and spread delta CI crosses
zero. The candidate remains opt-in only, with default `terminal_rollout_eval=False`;
no promotion, official-seed reservation, or default change follows.

The bag 1–6 window is narrow (only about one decision per game), which limits
external effect size even if the local proxy signal is real. Any further work
would need either a materially wider activation that still fits the clock or a
stronger endgame evaluator; this bounded bag 1–6 configuration is not advanced
to confirmation on this evidence.

## Artifacts

- `TERMINAL_ROLLOUT_PANEL_DEV_10_2026-12-27.json` (combined summary, rows, and
  game details)
- `docs/research/tools/terminal_rollout_panel_dev.py`
- `docs/research/discovery/TERMINAL_ROLLOUT_ACTION_2026-12-27.md`
- `docs/research/discovery/TERMINAL_ROLLOUT_VALUE_2026-12-27.json`
