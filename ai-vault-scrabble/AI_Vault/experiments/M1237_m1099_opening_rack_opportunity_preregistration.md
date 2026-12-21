# M1237 preregistration: M1099 opening rack opportunity and early deficit

## Question and cohort

How much of the early deficit pattern in the pinned M1099 Macondo SIMMING panel is associated with the first Mitsake rack's immediate legal scoring opportunity, and how much immediate score was left unclaimed by the logged first play? Include all 40 complete M1099 games (20 seat-swapped source-seed clusters), one first Mitsake decision per game. Do not select by game result, phase trajectory, or logged move. Validate the logged choice against the exact legal move set before analysis; stop if any game/rack/action is missing or illegal.

## Frozen measures

For each first Mitsake view, record: whether any legal bingo exists; maximum immediate legal score; logged first-play score; maximum-score regret (max legal score minus logged score); and count of max-score legal plays. Summarize by final game W/L and paired source-seed cluster. Compute win-minus-loss differences for bingo availability (percentage points), max legal score, and chosen-score regret. Bootstrap 20,000 times over the 20 seed clusters, resampling both seat-swapped games in each selected cluster together, fixed seed `12370001`. Report raw W/L counts, means and 95% percentile intervals. Treat this as descriptive association only: no causal conclusion, no adoption threshold, no source/default change, and no strength claim.

## Integrity and data handling

Freeze M1099 trace/summary hashes and NWL23 lexicon hash. Use the native exact legal generator, and independently verify its selected logged move and score against Python generation on all 40 roots before aggregation. Persist per-game numeric outcomes/features and opaque cluster/game hashes; do not persist racks, boards, move identities, or opponent hidden state. Preserve artifacts and run metadata. If any integrity gate fails, emit no aggregate inference.
