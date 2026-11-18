# M618 verification amendment: independent exact-value cross-check

**Date:** 2026-11-14. **Timing:** before the supplemental oracle run; after the original preregistered fixture output.

## Gap and scope

The original M618 runner compared the reachable game with `game_from_public_view` and then evaluated it using production `endgame.solve_exact`. That solver is not an independent oracle. Its reported move/value is therefore not independently verified, contrary to the intended exact-reference standard.

## Frozen correction

Preserve the original run and its result unchanged. Reconstruct the same fixed NWL23 self-play state (seed 61810001; first exact-eligible turn), then compare the production result against `mitsake/tests/test_endgame_oracle.py::oracle_choice`, which performs unpruned full minimax with a separate cache and enumerates every legal action. Require exact equality of score value and selected move label. No new seed, position selection, thresholds, treatment choices, or strength metrics. If the state is not reproducible or the values differ, classify the exact-value result as unresolved and do not claim M618 fully passed.

This supplement verifies the value calculation only. It does not expand the original scope to multi-ply search with a nonempty bag and does not establish playing strength.
