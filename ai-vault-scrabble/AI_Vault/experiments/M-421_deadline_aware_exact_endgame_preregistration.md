# M-421 preregistration: deadline-aware exact endgame search

## Hypothesis

M420 directly measured exact minimax as the source of all three M417 decision overruns. Add cooperative deadline checks inside exact alpha-beta recursion. Search legal root actions under the remaining decision budget; if every root action is resolved, return the exact minimax move. If the deadline expires, return a deterministic legal high-immediate-score fallback and mark the result inexact. Never promote a partially searched value as exact.

This is a hard correctness and compute-containment mechanism, not a claimed strength improvement. Total-decision budget configuration is explicit and opt-in in the current engine; when absent, preserve existing uncapped exact behavior. No champion/default change.

## External mechanism transfer

Stockfish's pinned `Search::Worker::iterative_deepening()` repeatedly searches under allocated thinking time; its root search retains the prior valid root ordering when a deeper iteration is stopped. Source at commit `def601cc156f7d41f9ddea76d74515eddf232aaf`: https://github.com/official-stockfish/Stockfish/blob/def601cc156f7d41f9ddea76d74515eddf232aaf/src/search.cpp, accessed 2026-11-11, lines 2601 onward. Transfer: recursive search must propagate an explicit timeout, avoid memoizing incomplete nodes, retain a legal fallback, and expose completion separately from value. Stockfish source is GPL; no code will be copied. Scrabble differs because exact endgame search uses a finite full-game tree and hidden-rack uncertainty has already collapsed to a known opponent rack when the bag is empty.

## Protocol

- Implement a new bounded exact solver API in Rust. Start its monotonic deadline before root legal-action generation. Check the deadline at recursive node entry and before descending to each action. Timeout propagates without writing incomplete transposition values.
- Select the initial fallback from all legal root actions by immediate score with deterministic tie-break; pass remains available. It is always a legal action. Return `complete=true` only if every root action is solved/pruned by sound alpha-beta bounds and the root loop finishes. A timeout returns fallback, `complete=false`, and node/time counters.
- Integrate only when an explicit total-decision deadline is configured. Pass remaining deadline minus the existing reserve. With no configured deadline, preserve `solve_exact` unchanged.
- Replay the three M420 M417 train/validation states with up to 5,750ms exact budget, using the frozen 6,000ms total decision deadline and 250ms reserve and 3 repetitions/state. Measure end-to-end wall, exact wall/nodes, completed flag, fallback flag and legality. For each state, compute a separate uncapped exact oracle once and compare returned move's terminal score-difference regret; oracle cost is outside the treatment wall budget. Do not open M417 test.
- Correctness fixtures: zero-budget returns a legal fallback marked incomplete; sufficient-budget result exactly matches `solve_exact` (score and action); a deadline-truncated node is not memoized; same-state rerun is deterministic. Preserve current user edits in endgame.rs and agents.py.

## Gates and falsification

Mechanism pass requires: all 9 bounded calls return legal moves; no full decision exceeds 6,250ms; all completed results match the uncapped exact oracle; all timeout results are labeled inexact and produce a fallback; Rust-focused tests pass. If any bound is violated, reject the implementation.

Research gate: no statistical strength gate and no production promotion. Report fallback score regret descriptively across only these three diagnostic states. If fallback regret is large, the deadline mechanism still passes but the fallback policy needs a separate, preregistered improvement before any adoption.

## Reproduction

After the implementation freeze is written, run the focused Rust/native tests specified by the repository skill, build the release extension, then run the frozen M421 replay script. The source freeze, runtime, exact oracle outputs, and all result hashes will be recorded before result inspection.
