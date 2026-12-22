# M1321 paired sole-feasible skip RNG contract preflight

**Scope:** local outcome-blind implementation check only. No official match seeds, W/D inference, champion change, or speed claim.

## Question

Does the native sole-feasible-root skip preserve the exact move and RNG transition of ordinary guarded rollout when both start from the same public view and pre-decision SearchAgent RNG state, while skipping only redundant reply move generation on eligible roots?

## Fresh control data

- Use seeds 13211001–13211128; collect the first player-0 public view/game with board >=8 tiles and bag 20–50, stopping at 16 distinct roots.
- During ordinary current-policy self-play collection, save the public view and the exact `agent.rng.getstate()` immediately before its baseline `choose` call. Then let the baseline continue the game. Keep public data and RNG state only; no hidden rack/outcomes.
- SearchAgent base: native candidates=6, trials=4, depth=1, equity candidate pool, hard score guard enabled, 2,000ms decision cap, no paired samples/extras or lead floor.

## Paired check

For each frozen root, create baseline and opt-in candidate agents from the exact same serialized pre-decision RNG state. Randomize whether baseline or candidate runs first. Repeat eight pairs/root with the same initial state. Use the same native extension and all settings; only the skip flag differs.

Pass criteria: all 16 roots produce identical moves, post-call RNG states, and deadline status between arms; every sole-feasible root (minimum 4/16) has baseline 24 simulations and candidate 0; all other roots have 24 simulations in both arms. No candidate call exceeds 2,000ms. Report decision times descriptively with per-root medians; this preflight is too small and blocked for an inferential speed claim.

Any failed move/RNG/deadline/work criterion stops the opt-in candidate. No post-result changes to criteria. A pass only supports continued implementation investigation; separate fresh-seed fair-clock game-total timing and W/D evaluation are required before retaining as a performance improvement or changing defaults.

## Frozen artifacts

Hash the preregistration, Python and Rust sources, NWL23 lexicon, compiled extension and collection/evaluation scripts before the fresh collection. Preserve all roots, RNG states, paired outcomes and timing records.
