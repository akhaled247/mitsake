# M561 analysis amendment 2: recover applied actions from transitions

**Recorded before any regret summary was computed.** The initial analysis stopped on its first row integrity assertion and emitted no outcome metrics.

## Integrity finding

The frozen turn observer records a move string from the selected `Move` before `Game.apply`, but that string is not a reliable serialization of the applied board-spanning play. Across the 17 complete games, the 200 play rows each have exactly one legal move matching the new-tile delta between `board_before` and `board_after`; the 15 remaining reply rows are exchanges. All 10 differences between the event's score delta and the replayed word score occur on terminal `playout` turns, where `Game.apply` adds rack settlement to the player's score. The other 190 play rows' event score equals the replayed word score. Integrity checks also confirm tile conservation, exchange legality, and bag/rack transitions for the complete cohort.

## Frozen analysis correction

For each play, identify the actual applied move by matching its exact placed-tile set, including blank identity, to the board transition and the captured rack. Require a unique legal match. Use that move's recomputed word score for immediate-score regret. Require the event score to equal the word score on nonterminal turns; on terminal playout turns allow the documented endgame settlement to be included in the score delta, while still using the replayed word score. For exchanges, validate exchanged tiles against the captured rack, the bag minimum, unchanged board and bag count, and zero score. Recheck pre/post 100-tile conservation and play draw counts.

Keep the original cohort, metrics, bootstrap, decision thresholds, and interpretation unchanged. Exact move agreement is computed from reconstructed placement identity against the frozen max-score proxy; the raw move-string comparison is discarded because the serializer is malformed for some applied moves. No full-game outcome, strength claim, or promotion inference is used.

This amendment changes only how the observed action and its immediate score are recovered from the frozen state transition. It does not choose or remove rows based on their regret or game outcome. Any nonunique play reconstruction or unexplained score/transition mismatch still invalidates the cohort.
