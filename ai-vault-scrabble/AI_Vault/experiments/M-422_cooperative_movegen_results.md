# M-422 results: cooperative movegen in exact endgames

## Disposition

**End-to-end gate failed.** The first registered replay call (seed 20267171, turn 10) took 6,557.0ms against the 6,250ms ceiling, so the cohort halted. M417 test remained closed.

## Phase diagnosis

The exact solver now uses Mitsake's existing `MovegenDeadlineGuard`; the separate diagnostic replay measured its bounded call at 5.749s, within the 5.75s solver budget. The full `SearchAgent.choose()` took 7.797s. Source inspection and counters show the exact branch then generated 1,388 legal root moves in Python solely to fill root-generation statistics, immediately before returning the exact solver's already legal move/fallback. This redundant post-solver work is the leading cause of the remaining overrun.

The diagnostic replay is not part of the registered cohort. The registered gate failure remains based on its first 6.557s call.

## What this establishes

The cooperative native movegen integration is active, and the solver stops at its budget in the diagnostic. However, the full decision path still violates the required wall ceiling. The bounded solver's complete parity and fallback-regret distribution remain unmeasured. This is not a strength result and is not eligible for production promotion.

## Follow-up

M-423 preregisters removing the redundant Python root generation from the exact-endgame return path. The exact solver's selected action is already legal by construction. Validate exact and fallback returns, then replay the same registered train/validation diagnostics under the unchanged 6.25s ceiling.
