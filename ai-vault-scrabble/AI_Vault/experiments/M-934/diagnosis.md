# M-934: root refill ordering in continuation rollouts

## Finding

The standard `depth2_trial_value` sampled the opponent's reply and opponent refill before drawing the root player's replacement tiles. The fixed-world `parallel_legacy_trial_value` did the same. In a real turn, the player refills immediately after playing: `mitsake/scrabble_engine/game.py` removes the played tiles, draws back toward seven, and only then finishes the turn. The rollout paths therefore assigned the first unseen draw tiles to the wrong player and changed both subsequent racks when the bag was small or tile-sensitive.

The normal mode now consumes the root refill first in both serial and parallel fixed-world paths. The opponent reply chooser still receives only its own sampled rack and the public board; the hidden root refill is not exposed to the reply policy. Specialized counter-search modes retain their existing separate refill handling.

## Verification

- Rust `search::` tests: 68 passed, including a fixed-world unit regression that checks root refill consumes the leading tiles before the opponent refill.
- Rebuilt release extension, then `mitsake/tests/test_depth2_rollout.py -k m795_parallel_fixed_world_value_matches_serial`: 18 passed across depths 2, 4, and 6 and bag-size variants.
- Source before/after hashes: M932 corrected snapshot `eba4c7862c1b909a90844aa07ae6db6d025fc51b3f7ce3c32396eca1d1b3eabe`; current source `e284d8f41bf0fe5ce5892aa2300a6cce6fb493ef9f13be83462142263db3eb49`. The isolated patch is `refill_order.patch`.

## Scope

This repairs rollout transition order. It does not establish that the opponent reply policy or leaf values are accurate, and no games or strength/performance comparisons were run for this change. Existing frozen experiments and binaries keep their historical transition behavior. Any strength evaluation needs fresh public states and a preregistered independent comparison; no tuning on M-933's five seed clusters is authorized by this diagnostic.

M-933 was analyzed after all five pairs passed integrity. Corrected retained-leave charging had mean paired spread change +56.2 points/game (95% CI [-53.0, +165.4]), but geomean thinking-time ratio was 1.047 (one-sided 95% upper 1.217). The preregistered screen gate failed; the candidate is not promoted.

The separate M934 position audit completed on ten unused public M916 states (two states in each of five source-game clusters). It found a seed-clustered mean rollout-utility shift of -3.58 points (descriptive 95% t interval [-11.31,+4.15]) and changed the best among four static-KLV candidate roots in 5/10 states. This measures model sensitivity, not accuracy. See `position_summary.md`, `position_analysis.json`, and the frozen raw files.
