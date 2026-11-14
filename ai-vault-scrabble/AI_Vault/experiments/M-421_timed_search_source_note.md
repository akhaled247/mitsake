# M-421 source note: timed exact search

- Source: Stockfish `src/search.cpp`, `Search::Worker::iterative_deepening`, commit `def601cc156f7d41f9ddea76d74515eddf232aaf`; https://github.com/official-stockfish/Stockfish/blob/def601cc156f7d41f9ddea76d74515eddf232aaf/src/search.cpp
- Accessed: 2026-11-11. The implementation iterates search under allocated time and preserves the root move state across iterations/stops.
- Transfer to Mitsake: use a monotonic deadline, make interruption explicit in recursive returns, discard incomplete node values, and return a previously verified legal action with a separate exact-completion flag.
- Assumptions: Scrabble endgame terminal utility is deterministic once the bag is empty and both racks are known; alpha-beta can be interrupted only at safe node/action boundaries.
- Computational cost: O(nodes searched), with timer polls at recursion/action boundaries; no extra model or external runtime.
- Evaluation setting: Stockfish plays chess; its benchmark claims do not transfer to Scrabble. This is an implementation pattern only.
- Licensing/provenance: GPL-3.0 source; no code copied or adapted textually.
- Falsifiable prediction: explicit cancellation prevents the M417 exact-solver branch from exceeding its allotted 5.75s by more than the registered 6.25s end-to-end ceiling while returning a legal fallback; completed searches match existing exact solver.
