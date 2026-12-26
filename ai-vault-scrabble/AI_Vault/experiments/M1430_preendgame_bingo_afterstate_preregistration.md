# M1430 preregistration: pre-endgame bingo-afterstate policy screen

## Question

Does choosing a static-equity-nonregressing alternative with higher common-world after-refill seven-letter anagram probability improve paired terminal match points on fresh local self-play roots?

M1429 showed a positive but small board-legal signal on 116 outcome-blind development roots: mean +0.0174 probability, 95% seed-cluster bootstrap CI [+0.0035,+0.0370], over 64 held-out public-compatible worlds. It also omitted opponent replies. M1430 tests terminal outcome value on a separate, prospectively fixed self-play seed block.

## Frozen comparison

- Baseline root action: production SearchAgent (`candidates=6`, `trials=4`, depth 1, equity candidate pool, exact endgame enabled at six tiles, 2,000 ms decision cap).
- Candidate: legal plays in the native static-equity top eight whose static equity is at least the baseline action's static equity. Among these, select the action with the highest estimated probability that its post-play, post-refill rack is a seven-letter NWL23 anagram. Estimate with 64 public-compatible physical worlds, uniformly allocating unseen tiles to the opponent rack and remaining bag; deterministic seed is derived from root seed and ply. Ties preserve the first static-equity-ranked action. If no candidate strictly beats baseline estimated probability, keep baseline.
- The evaluator is rack-anagram potential only. It does not use board legality or opponent replies in selection. The candidate's terminal value is measured after the actual full-information game resumes.
- Root generation: fresh local self-play using the fixed M1379 static top-eight continuation policy; select the first SearchAgent decision at ply >= 12 with bag count 1..14. Main seeds 143000001–143000080. Smoke seed 143099999, not in main.
- For each root, clone the same full game state, apply baseline/candidate root actions, then finish both branches with the same seeded continuation RNG and fixed M1379 static top-eight policy. Terminal score determines actor W/D/L and match points. Identical root actions share one continuation.
- Outcome labels stay unopened until all 80 roots complete and replay/legality/terminal integrity checks pass. No official match seeds or serious-opponent strength claims.

## Advancement screen

Advance only if at least 8/80 root actions change, candidate-minus-baseline mean match points is at least +0.05/root, its two-sided 95% percentile bootstrap CI over the 80 independent root seeds has lower bound above zero, and mean spread delta is nonnegative. Report W/D/L transitions, spread, per-game chooser time, and all integrity failures regardless. Failure closes this policy route; no thresholds are retuned after outcomes. Passing is diagnostic evidence only and requires a new fresh serious-opponent comparison before any strength claim or integration.
