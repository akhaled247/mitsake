# M664 terminal-score replay correction

**Date:** 2026-11-16, before data collection, M658 row/outcome access, or training.  
**Status:** Prospective correctness amendment; label definition, splits, model, loss, metric, gate, and compute cap unchanged.

## Source finding

The source-level audit of the M658 turn log found `totalscore` and `oppscore` are written **after** `Game.PlayMove` (`automatic/game_runner.go::PlayBestTurn`). `Game.PlayMove` can run `endOfGameCalcs` on a terminal action, which transfers remaining-rack points to the player on turn. Therefore the final turn's two post-move scores may include terminal adjustments. The earlier M657 builder tracks only the acting player's logged `totalscore` and compares the resulting pair to final summary scores; that check is not sufficient for every terminal path, and M657 itself had no completed M658 replay validation.

## Frozen correction

M664 now requires `oppscore` in the turn schema and replays the score pair from the logged post-move `totalscore` and `oppscore` after every turn. For every nonfinal row, verify that the actor's post-move score equals the prior actor score plus the replayed move score and that the opponent score is unchanged. For the final row, permit the pinned Macondo end-rack settlement, then require both post-move scores to match the ordered per-game summary scores exactly. Also verify per-player turn-row counts against the summary's ordered turn-count columns. Summary scores remain the sole W/D/L target. `oppscore` is integrity-only and must never enter state features, baseline features, training inputs, or prediction metrics.

This amendment fixes the target/replay correctness risk before outcome access. If a real log violates the frozen checks, fail closed and retire that validation block; do not weaken reconciliation or substitute labels after seeing results. The Macondo algorithm is referenced from source only; no code or weights are copied.

The implementation freeze also records SHA256 fingerprints for the loaded `scrabble_native` package files, including an installed extension outside the checkout, and verifies those fingerprints before replay. This preserves the exact native runtime used for state/action construction without adding external files to the repository-relative source manifest.
