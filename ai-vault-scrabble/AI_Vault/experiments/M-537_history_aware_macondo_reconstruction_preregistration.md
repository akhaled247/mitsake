# M537 preregistration: history-aware Macondo reconstruction

**Date:** 2026-11-13. **Class:** replay parity and inference-path feasibility; no strength inference.

## Finding motivating this experiment

M536 found `PrepareFinder: no events` in all 12 calls. A single CGP snapshot loses move history. M537 tests the smallest supported route to restore history using Macondo v0.13.9's GCG parser and `game.NewFromHistory`.

## Frozen intervention

- From the already opened M530 trace, reconstruct the M535 later position (seed 20269678/game 0/turn 9). Emit a GCG history containing only events before that decision, with exact event racks from deterministic replay, plus a `#rackN` pragma only for the current player. Store the target public CGP and the history as separate inputs.
- In an isolated helper, parse the GCG with pinned Macondo `gcgio.ParseGCG`, set the current known rack, instantiate with `game.NewFromHistory`, and hide the unknown current opponent rack from simulation. Do not set `UseOppRacksInAnalysis=true`.
- Before running the bot, compare reconstructed history state with the target CGP: board squares including blank identity, scores, player on turn, bag count, and current player's rack. Any mismatch fails the reconstruction gate and no inference call is made.
- If parity passes, call `SIMMING_INFER_BOT` at budget 50, fixed seed/thread, 3s context, with direct M536 RangeFinder telemetry. One call only; no strength inference. Report preparation/inference errors, sim count, posterior size, and decision context status.

## Gates and interpretation

The primary gate is exact public-state parity and a history event count equal to the trace turn. The mechanism feasibility gate requires `PrepareFinder` success and `Infer` attempted. Nonzero posterior support is reported but does not imply calibration or strength. The hidden current rack must not be used in the RangeFinder input or decision metrics. Any parity failure stops the call and becomes a reconstruction failure, not an algorithm result. No competitive seeds, defaults, champion, or EX-182 changes.
