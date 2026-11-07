# M-265 survey: principal-variation search for bounded PEG

## Mechanism

Principal-variation search (PVS) gives the first ordered action a full alpha-beta window. Later actions are searched with a zero-width scout window to test whether they can beat the current bound; only a scout that lands inside the full window is re-searched at full width. In an integer-valued search, the scout uses an adjacent-score interval. Correct move ordering matters: if the first action is not strong, extra re-searches can cost more than full-window alpha-beta.

Stockfish's official search implementation distinguishes principal-variation and non-PV nodes and uses null-window search for the latter in its alpha-beta search; see [Stockfish `src/search.cpp`](https://github.com/official-stockfish/Stockfish/blob/master/src/search.cpp) and its search declaration in [`src/search.h`](https://github.com/official-stockfish/Stockfish/blob/master/src/search.h). This is mechanism research only; no source or tuning data is copied.

## Mitsake fit and risk

The current bounded one-bag PEG continuation already uses alpha-beta, TT action ordering, and stage-zero score ordering, but searches each child with the full current window. PVS could reduce nodes while preserving the completed minimax value. Unlike EX-249 aspiration windows, PVS acts inside each recursive node rather than only around a completed iteration's root value. The main risk is that Scrabble action ordering is less stable than chess PV ordering, causing re-search overhead.

EX-249 failed before executing aspiration: it completed zero physical finalist worlds. EX-250 therefore measures activation and finalist-completion fidelity explicitly. No panel spread will be interpreted as PVS evidence unless scout searches occur and a complete all-world finalist returns without fallback.

## Preregistered package

At each bounded PEG alpha-beta node, keep the current deterministic move ordering. Search the first action with the current alpha-beta window. For each later action, search with an integer zero-window scout at the current parent bound (`[alpha, alpha+1]` at maximizing nodes; `[beta-1, beta]` at minimizing nodes), clipped to the current full window. Re-search full-window only when the scout returns strictly inside the current full window. Keep the existing iterative TT and full-window iterative depths; EX-248 LMR and EX-249 aspiration remain off.

Correctness target: deterministic fixture values must exactly match the current full-window alpha-beta result at the same depth. Collect node, scout, re-search, completed-world, and fallback counts.

## Decision

Proceed to EX-250 as a new chess search mechanism aimed at reducing the same bounded continuation's cost. EX-249's fidelity failure motivates an explicit stop gate. Exploration uses the owner-approved post-EX-239 compute limits; official promotion remains frozen on EX-182.
