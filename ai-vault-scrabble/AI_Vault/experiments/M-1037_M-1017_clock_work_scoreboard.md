# M-1017 clock/work scoreboard (read-only, 2026-12-13)

Source: `M-1017_control_results.json`, `M-1017_treatment_results.json`, `M-1017_analysis.json`, and the frozen M-1017 preregistration. This is artifact analysis only; no games or seeds were invoked here.

| Metric (80 games/arm; 40 paired clusters) | Control | M-1016 parallel inner movegen |
|---|---:|---:|
| Opponent | Macondo v0.13.8 `macondo-level5-prob` | same |
| Match W-D-L | 49-0-31 | 56-0-24 |
| Mean spread vs Macondo | +23.96 | +35.88 |
| Paired spread delta | — | **+11.91**, 95% CI **[−13.75, +37.58]** (primary gate fails) |
| Root workers | 1 | 1 |
| Inner movegen workers | 1 | 4 |
| Depth-2 decision telemetry rows | 905 | 914 |
| Completed full depth-2 trials | 310,189 | 386,646 (**+24.65%**) |
| Requested trial calls | 311,023 | 387,533 |
| Calls reaching the 1200 ms cap | 839 / 905 (**92.71%**) | 892 / 914 (**97.59%**) |
| Mean recorded depth-2 decision time | 1182.9 ms | 1214.7 ms |
| Game-total Mitsake decision wall | 13.80 s/cluster | 14.40 s/cluster |
| Paired wall delta | — | +0.598 s, 95% CI **[−0.026, +1.222]** |
| Process CPU / Macondo actual thinking time | unavailable | unavailable |

## Representative losses

- Seed **20301455**: score **293–555**, spread **−262**; 9 Mitsake decisions, all 9 depth-2 calls capped/fell back; game-total decision wall **11.58 s**.
- Seed **20301458**: score **354–585**, spread **−231**; 14 decisions, 12 depth-2 cap/fallback calls; wall **16.40 s**.

These are game-level examples, not causal move diagnoses. The JSON has no GCG/move history or Macondo thinking-time trace, so these losses cannot support move-replay attribution or bilateral clock efficiency.

## Source-backed local clock target

`search.rs` installs `MovegenDeadlineGuard` on the search thread only when `cooperative_movegen_deadline` is enabled. M-1016's parallel reply/response movegen starts four scoped workers in `movegen.rs`; worker threads do not inherit that thread-local deadline. The M-1017 route left cooperative movegen disabled, so the panel did not test cooperative cancellation. A bounded local follow-up should propagate an explicit absolute deadline to parallel inner movegen workers, discard incomplete reply/response generations instead of folding partial values, and compare cap crossing, full completed trials, action parity, and game-total wall on fresh local fixtures. The M-1017 official seeds are consumed and must not be replayed.
