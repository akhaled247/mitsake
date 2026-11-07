# M-264 survey: aspiration windows for bounded PEG search

## Mechanism

Chess engines use the previous completed iterative-deepening score as a prediction for the next depth. They search a narrow alpha-beta window around that score, then widen and re-search after a fail-low or fail-high. The intended gain is fewer nodes when the prediction holds, while widening preserves the exact minimax result when it does not.

The official Stockfish `Search::Worker::iterative_deepening()` initializes alpha/beta from the previous root score and progressively enlarges the window after fail-low/high; see [Stockfish `src/search.cpp`](https://github.com/official-stockfish/Stockfish/blob/master/src/search.cpp) (iterative-deepening aspiration loop). This is mechanism-level research only; no source or tuning constants are copied.

## Mitsake fit and risk

Mitsake now has iterative depth-1..3 alpha-beta for one-bag known-rack PEG continuations with a local transposition table. Each iteration currently searches the full integer window. Aspiration could reduce work at depths 2–3 if the prior iteration predicts the value. The risk is Scrabble score swings and terminal rack transfers causing wide iteration-to-iteration changes, which would trigger repeated re-searches and waste the tight PEG deadline.

EX-248 confirmed the eligible one-bag state is rare: its ten-game treatment confirm had zero eligible decisions. Therefore EX-249 is a bounded architecture/fidelity exploration, not an assumed strength test. It must count eligible PEG decisions, completed worlds, aspiration fail-low/high events, re-search work, and full-depth equivalence. No eligible decisions means the panel is inconclusive and the mechanism is closed for this court unless a materially broader reachable-state design is proposed.

## Preregistered package

Use previous completed-iteration value as the center of a fixed ±12 spread-point window at depths 2 and 3. On fail-low or fail-high, widen geometrically (double the half-width, at least +1) and repeat until the value is inside the window or the shared deadline expires. Depth 1 stays full-window. Continue using TT bounds and the existing atomic all-world fallback; do not enable EX-248 LMR. Compare against EX-182 policy at the same 6,000 ms decision cap. This is one integrated treatment package.

Primary implementation outcome: reduce PEG node count / elapsed refinement time without changing the completed full-window minimax value on deterministic fixtures. Panel outcomes are exploratory; activation and completed-world fidelity are required to interpret any spread.

## Decision

Proceed to EX-249 because aspiration windows have not been tested in this PEG search, despite the prior TT/LMR mechanisms. The exploration allowance supplies sufficient time for a controlled 5-game screen and, only if activation/fidelity gates pass, an independent 20-game treatment/control exploration confirm. Official promotion remains frozen on EX-182.
