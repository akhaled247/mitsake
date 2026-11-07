# EX-235 results: bound-aware exact-endgame transposition table

## Disposition

**Ambiguous; rung 13 remains uncleared.** The 20-game confirm mean was **−6.2 spread** (95% CI **[−51.50, +39.10]**), score rate **0.40** (8–12). It clears neither the significant-win bar nor the significant-loss rule. Do not advance or promote this mechanism.

The registered five-game screen was **−23.2** (95% CI **[−53.23, +6.83]**), score rate **0.20** (1–4), not crushed, so the confirm proceeded. The separate hasty guardrail was **+14.4** (95% CI **[−34.26, +63.06]**), score rate **0.60** (3–2), and showed no clear collapse; it is diagnostic only.

## Intervention and correctness gates

The single intervention was typed `Exact` / `Lower` / `Upper` transposition-table entries in the Rust exact endgame alpha-beta solver. Stores classify against the original window; probes return exact entries, use lower bounds only for fail-high/window tightening, and upper bounds only for fail-low/window tightening. The state key, root ordering, search policy, and exact threshold 6 were unchanged.

Correctness checks compared the solver against an unpruned reference minimax on tiny bag-empty states and verified narrow-window bounds do not poison a later full-window search. `maturin develop --release` succeeded; Rust tests passed **17/17**; focused Python endgame/oracle tests passed **7/7**. Pre-change pytest passed **442 passed, 1 skipped**. Required post-change pytest passed **444 passed, 1 skipped in 385.01s**. No quality floor was changed.

## Panel diagnostics

| Panel | Games | Mean spread (95% CI) | Score rate | Cap hit | Full depth-2 trials | Depth-1 fallbacks | Exact solves / nodes / seconds | Mean search ms/decision |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Screen, seeds 20264256–60 | 5 | −23.2 [−53.23, +6.83] | .20 | .2414 | 7,339 | 557 | 1 / 141,160 / 6.686 | 1,035.0 |
| Confirm, seeds 20264256–75 | 20 | −6.2 [−51.50, +39.10] | .40 | .2664 | 28,501 | 2,995 | 5 / 45,661 / 1.557 | 858.9 |
| Hasty guardrail, seeds 20264276–80 | 5 | +14.4 [−34.26, +63.06] | .60 | .1552 | 6,696 | 648 | 4 / 21,131 / .976 | 818.4 |

The confirm recorded 229 search decisions and 61 cap hits. The exact solver ran only five times across the 20 games, so this correction had limited exposure in this panel. The registered screen was not crushed, and the confirm ran on the same seed block.

## Timelines and loss patterns

All replay timelines are complete: screen **120 turns / 5 games**, confirm **469 turns / 20 games**, guardrail **118 turns / 5 games**. The confirm JSONL was recovered after an overlapping replay invocation truncated its first portion: the ten completed entries for game indices 10–19 were retained, indices 0–9 were replayed separately, then the complete set was validated (20 indices, 469 unique turn records, all games terminated) and sorted by game index and turn. The panel JSON files were not modified.

Same-seed replay can diverge from the wall-clock panel. Examples among the largest panel losses include seed 20264271 **−200 panel / −2 replay**, 20264267 **−134 / −47**, 20264259 **−126 / −32**, 20264274 **−88 / −74**, and 20264261 **−83 / −99**. Panel scores remain authoritative.

The confirm loss timelines show recurring high-scoring opponent plays: seed 20264267 included `TRuDGES` 68, `DENTURES` 67, and `APRONED` 87; 20264259 included `STANDbY` 78 and `GLISTER` 72; 20264274 included `iNTAKEs` 94, `HELLBENT` 78, and `TRESSING` 80; 20264261 included `DRIFTNET` 76, `OCELOID` 84, and `INARmING` 72. Seed 20264271's replay included `SIDEREAL` 60 and `VENATION` 76. Timeline records do not provide placed-tile counts, so these are reported as high-scoring plays, not labeled as bingos.

## Artifacts and reproduction

- Screen panel: `bench-external/EX-235_scrun_20264256_5games.json`
- Confirm panel: `bench-external/EX-235_confirm_20264256_20games.json`
- Guardrail panel: `bench-external/EX-235_guardrail_20264276_5games.json`
- Timelines: `traces/EX-235-screen-timeline.jsonl`, `traces/EX-235-confirm-timeline.jsonl`, `traces/EX-235-guardrail-timeline.jsonl`
- Runtime: `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, `PYTHONUNBUFFERED=1`.
- Confirm command: `python scripts/ex043_macondo_panel.py --experiment-id EX-235 --macondo-opponent macondo-simming --base-seed 20264256 --games 20 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-235_confirm_20264256_20games.json --overwrite`.
- Guardrail used the same command with `--macondo-opponent macondo-hasty-cgp`, seed `20264276`, five games, and the guardrail JSON path. The screen used `macondo-simming`, seed `20264256`, five games, and its screen JSON path.
- Timeline replay command used `python scripts/game_timeline_replay.py --panel-json <panel-json> --timeline-id EX-235-<screen|confirm|guardrail> --jsonl-out <timeline-path> --max-games <5|20> --overwrite` with the same Rust court.

Panel JSON records git revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466`. The working tree was dirty, so that revision does not contain the uncommitted EX-235 implementation. No commit was made.

## Next action

Close the bound-semantics correction: it preserves exact minimax behavior but does not show a rung-13 strength gain, and exact endgames were rare in the confirm. Keep the rung blocked and move to a distinct chess search-ordering mechanism under a fresh survey, registered seed block, and preregistration.
