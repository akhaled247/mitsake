# M1401 preregistration — frozen spatial legal-action ordering

M1400 passed square-level proposal feasibility, but did not test whether its signal ranks legal moves. Test that distinct question with the unchanged M1373 candidate (SHA-256 `5b6e44851f1f50d03424999c85c7f9a26e39b9ca556edbf78d47998951143f31`) on 120 fresh M1122-policy local games, seeds 14010001–14010120, one CPU worker and local NWL23. No game totals, W/D/L, hidden racks, or final outcomes may be inspected or stored.

For each actor's actual play turn with a pending M1122 afterstate, enumerate legal plays and score each by the sum of frozen `self_win_square` probabilities on its newly occupied squares (the fixed additive expected-square-hit objective). Compare the rank of the actually selected M1122 action against its static-equity rank. Report per-game reciprocal rank and top-8 hit rate for both orderings, paired differences, and 20,000 game-cluster bootstrap intervals (seed 14010123). Preserve ties by stable legal generator order. Exclude non-play turns from both arms; disclose transition count and runtime. Persist only per-game aggregate metrics and hashes, never position/action rows.

Advance only if the paired MRR difference's cluster-bootstrap 95% lower bound is above zero and the head top-8 hit-rate difference lower bound is no worse than −0.02. This is behavioral ordering evidence on M1122-generated play, not strength evidence. A pass warrants an independent terminal-value screen; it does not authorize engine integration or a default change. No official match seeds or opponent panel.


## Prospective execution note

The first invocation used the originally listed block 14010001?14010120 and completed its metric calculation, but a summary bookkeeping exception occurred before any result artifact was written or metrics were emitted. Retire that entire block. Corrected the aggregate transition counter and exercised it on isolated smoke seeds 14019001?14019003. The formal block above is fresh; all estimands and decision thresholds are unchanged.
