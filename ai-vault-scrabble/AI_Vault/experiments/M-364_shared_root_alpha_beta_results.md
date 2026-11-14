# M-364: shared-root alpha-beta endgame search — results

## Disposition

The preregistered incremental move-quality hypothesis failed on this reused development set. Shared-root alpha-beta selected the exact same move as last-completed-iteration salvage on all 12 M-360 positions. Both had mean exact regret 0.417 points; the paired regret delta was 0.0 with game-cluster bootstrap 95% interval [0,0], short of the required >=2-point reduction and upper endpoint below zero.

The implementation showed a separate compute-efficiency signal. All 12 root searches completed the registered four-ply iteration. Shared-root wall time averaged 292 ms (95th percentile 1,004 ms) versus 758 ms for salvage and 767 ms for depth-3-only control, under a matched configured budget of 250 ms per candidate (2,000 or 2,250 ms per position). The selected moves were identical to salvage despite using about 38% of its measured wall time on average. This is an encouraging development result, not evidence of better strategy or full-game strength.

Control mean regret was 4.11 points on its nine positions with a selectable action. Shared-root and salvage both had 0.417-point mean regret over all 12. PEG1's edge over raw score remains visible, but M-364 does not show an incremental decision-quality gain from root coupling at the tested depth.

## Correctness and evaluation notes

- The native release binding built successfully.
- Focused Rust fixture passed: shared-root alpha-beta matches independent full-window candidate searches at the same completed depth and returns the prescribed immediate-score fallback with a zero-time budget.
- All root candidates matched legal native actions. The candidate set was the immediate-score top eight plus the observed play when absent; exact-best actions were not injected.
- Exact forced-action values were solved from the opponent-to-move perspective and negated back to the original mover. All completed exact values were bounded by the exact root optimum.
- Twelve M-360 development states were evaluated; 20 unique forced actions were exact-solved. No strength seeds or panels were used.
- **Preregistration wording defect:** its mechanism-gate sentence says every completed root iteration must agree with exact full-game forced-action values. Fixed-depth PEG estimates are not expected to equal full-game exact minimax. The implementation was checked against the preregistered independent fixed-depth search parity fixture, while exact values were used only for selected-action regret and root-optimum monotonicity. The impossible sentence was not silently reinterpreted as an exact-equality result. This run remains a development diagnostic and cannot count as confirmatory evidence.

## Per-position results

| Cohort / game / turn | Tiles | Shared ms | Salvage ms | Control regret | Salvage regret | Shared-root regret | Shared = salvage action |
|---|---:|---:|---:|---:|---:|---:|---|
| M352 / 0 / 22 | 7 | 102 | 269 | 0 | 0 | 0 | yes |
| M352 / 1 / 21 | 8 | 20 | 30 | 0 | 0 | 0 | yes |
| M352 / 3 / 21 | 7 | 1,005 | 1,835 | unavailable | 0 | 0 | yes |
| M352 / 9 / 21 | 5 | 132 | 388 | 0 | 0 | 0 | yes |
| M352 / 13 / 21 | 7 | 75 | 257 | 0 | 0 | 0 | yes |
| M357 / 1 / 21 | 7 | 102 | 127 | 5 | 5 | 5 | yes |
| M357 / 2 / 20 | 6 | 47 | 195 | 0 | 0 | 0 | yes |
| M357 / 4 / 22 | 8 | 970 | 2,003 | unavailable | 0 | 0 | yes |
| M357 / 5 / 21 | 8 | 757 | 2,002 | unavailable | 0 | 0 | yes |
| M357 / 7 / 23 | 5 | 53 | 217 | 0 | 0 | 0 | yes |
| M357 / 11 / 21 | 5 | 234 | 1,751 | 32 | 0 | 0 | yes |
| M357 / 13 / 25 | 5 | 12 | 24 | 0 | 0 | 0 | yes |

The three unavailable control selections had no usable depth-3 value across the candidate set. Salvage and shared-root completed a decision in each. In the M357 game 11 state, shared-root/salvage removed 32 points of regret relative to the control's selected move.

## Interpretation and next experiment

Root alpha-beta coupling appears to recover the salvage choice with substantially less measured compute on these states. A direct depth extension is the next hypothesis: use the measured slack to search beyond the current three plies after the root action, under the same total per-position budget. This is a new development experiment, not an authorized production change. It must use the frozen M-360 set as development only, retain all 12 rows, and require fresh-position confirmation before any strength trial.

## Artifacts and reproduction

- Preregistration: [`M-364_shared_root_alpha_beta_preregistration.md`](M-364_shared_root_alpha_beta_preregistration.md)
- Raw data: [`M-364_shared_root_alpha_beta.json`](M-364_shared_root_alpha_beta.json)
- Evaluator: `mitsake/scripts/m364_shared_root_alpha_beta.py`
- M-360 source SHA-256: `4ac3f2da0e9f27a18ffd93bc1167c8fac90d005a80f6ea3ee96fa0aa8c86e265`
- M-352 trace SHA-256: `4b9aee48b27f631e9f9f839a754b5fdf3096ec47714d7a8a1233549d6962dc2f`
- M-357 trace SHA-256: `007e5158d41034020cbb8c9341b80e0e6f226c46219c5d532e206aaee989085a`
- Evaluator SHA-256: `63a2aa104a6f9a631dfe6ebbb8cec9b19a5c391c3f5610b8f2a578b918908db5`
- Runtime: 147.6 seconds, 20 exact forced-action solves.

From `mitsake/`:

```powershell
..\.venv\Scripts\python.exe scripts\m364_shared_root_alpha_beta.py --wall-cap-seconds 7200
```

No production defaults, exact threshold, champion, or promotion criteria changed.
