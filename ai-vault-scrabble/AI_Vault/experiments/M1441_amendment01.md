# M1441 amendment 01 — solver side-to-move contract

The first two-root smoke stopped before persisting any branch result. The native bounded outcome solver raised `ValueError: outcome solver requires root player to move` when a public continuation reached bag-empty with the other seat to move. This is an implementation error; no aggregate, outcome, or advancement metric was produced.

For the rerun, call the exact solver from the actual side-to-move. Convert the returned W/D/L category back to the original root actor by sign inversion when that actor is not on turn. Keep the original 250 ms cap, roots, worlds, action pair, and all advancement thresholds unchanged. Preserve the failed trace in the conversation/tool record; the registered screen remains M1441.
