# M-429 results: corrected fallback continuation values

All nine M423 fallback continuations were re-solved from the actual side to move; values were converted back to the original player's perspective. Corrected outcomes:

- 20267171:10: root ?38, continuation ?58, regret 20 (all three repeats).
- 20267202:13: root ?38, continuation ?47, regret 9 (all three repeats).
- 20267238:12: root 40, continuation 40, regret 0 (all three pass repeats).

All corrected regrets are nonnegative. This removes the apparent exact minimax inconsistency from M424?M427: previous continuation calls incorrectly maximized for the original player when the opponent was to move. The corrected values support consistency on these diagnostics, not general strength. M417 test remained unopened.
