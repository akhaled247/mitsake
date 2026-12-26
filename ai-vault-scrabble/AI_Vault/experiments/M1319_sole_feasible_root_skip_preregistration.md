# M1319 sole-feasible guarded-rollout skip preflight

**Scope:** fresh, outcome-blind local engineering diagnostic. No official match seeds, opponent panel, strength inference, or champion change.

## Question and mechanism

The native 6x4 guarded rollout evaluates six static roots, then rejects a rollout winner scoring below static rank one and returns rank one. On a state where rank one is the only candidate scoring at least its score, every fully completed rollout result must return rank one under the unchanged guard. Measure how often this condition occurs and how much rollout work it currently consumes. A later fast path is conditional on an exact source-level proof for each supported dispatch and preservation of RNG/deadline behavior.

## Frozen diagnostic

- Use fresh self-play seeds 13193001–13193128; collect the first player-0 public view per game with at least 8 board tiles and bag count 20–50; stop at 16 distinct views.
- Use local NWL23 and the compiled native extension, SearchAgent candidates=6, trials=4, depth=1, equity candidate pool, existing score-sacrifice guard enabled, normal 2,000 ms decision cap. Skip exact-endgame and non-play/empty-play dispatches.
- Before running SearchAgent, call the same native equity top-six ranker and count roots with immediate score >= static rank one's score. Sole-feasible means exactly one, which must be rank one. Do not inspect game outcomes.
- Run the ordinary SearchAgent decision once on each view. Report sole-feasible prevalence, actual final/static action identity, completed rollout simulations, decision time, and per-state activation. Retain public views and action keys only.

## Decision rule

Proceed to an implementation proof only if at least 4/16 states are sole-feasible and every such ordinary guarded decision returns static rank one. Otherwise close as insufficient opportunity. No code change is authorized by this preflight alone. Any implementation must retain choices on all supported modes and validate seeded RNG state, deadline/fallback behavior, exact/endgame/exchange dispatch, ties and partial work. A speed claim requires paired game-total timing under the same fair clock; skipped rollout work alone is not a strength claim.

## Integrity

Freeze script, ranker/search sources, lexicon and config before collecting views. No hidden racks, terminal outcomes, KLV export, or official seed registry mutation.
