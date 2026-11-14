# M535 preregistration: later-state inference-budget feasibility

**Date:** 2026-11-13. **Class:** posterior-execution feasibility on previously opened traces; no strength inference.

## Hypothesis

M532-M534's first qualifying state produced zero posterior racks, making budget behavior uninterpretable as useful rack inference. A deterministic later-turn state with at least five search-player plays and a preceding non-bingo opponent choice will exercise the v0.13.9 rangefinder and return nonempty posterior support under at least one bounded leaf budget.

## Frozen selection and procedure

- Replay the frozen M530 public traces in seed/game/turn order. Select the first state on the opponent's turn where at least five search-seat plays have occurred, bag count is at least 15, and the immediately preceding search-seat play placed 1-6 tiles. Reconstruct and verify the state using the existing rule replay; do not inspect hidden rack contents for selection.
- Use the unchanged M534 instrumented CGO-enabled helper, one thread, fixed M532 helper seed, 3s decision context, budgets 50/100/200, three repeats each, 15s process timeout and 240s cap. Report process wall, internal BestPlay time, context expiry, inferred rack count, details, and action.
- Primary mechanism gate: at least 8/9 calls report `inferred_racks > 0`. Record the registered 3s clock behavior descriptively; no strength inference. No retries, seed changes, or settings changes.
- The M530 traces are already opened calibration data and this is a feasibility probe only. No competitive seeds are reserved or consumed.

## Falsification

If fewer than 8/9 calls produce nonzero posterior support, the selected fixture/settings do not establish usable inference execution. Do not launch a strength panel; inspect preparation errors and the pinned rangefinder path before another experiment.
