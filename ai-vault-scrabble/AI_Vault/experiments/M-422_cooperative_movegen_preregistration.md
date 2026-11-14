# M-422 preregistration: cooperative cancellation in exact endgame move generation

## Hypothesis

M-421's end-to-end overrun is caused by exact endgame legal-action generation that cannot observe the decision deadline. Mitsake already has a thread-local `MovegenDeadlineGuard` checked cooperatively by trie move-generation traversal, but the exact endgame solver does not install it. Activate this existing guard at each bounded legal-action generation. Treat an interrupted recursive action list as incomplete and propagate timeout without memoizing it. At the root, retain moves generated before cancellation and select a deterministic legal fallback from those moves plus the always-legal pass.

This tests compute containment and exactness, not playing strength. The mechanism is structurally different from adding reserve or tuning alpha-beta.

## Baseline and treatment

Baseline: frozen M-421 implementation and its failed 6,569.5ms first attempt on M417 training state (20267171, turn 10), against the 6,250ms end-to-end limit. Treatment: install `MovegenDeadlineGuard(Some(deadline))` around exact-search move generation, use the guard interruption flag to distinguish complete lists from partial lists, and preserve a deterministic fallback from partial root moves. Cross-mask packing itself is not currently cancellation-aware; record this residual work and measure total wall behavior. Preserve unbounded APIs and behavior for all existing callers. Do not change production defaults.

## Predictions and test

1. Add focused tests: ample-budget exact results match uncapped minimax; forced move-generation interruption propagates as incomplete; any root fallback selected from partial results or pass is legal; no interrupted child value is memoized.
2. Record exact-solver elapsed time, full `choose` wall time, completion/fallback status, nodes, and endgame utility. Use the existing guard interruption flag as the direct mechanism observation.
3. Replay the same three M420 M417 training/validation states, three repetitions each, with 5,750ms exact-search maximum under a 6,000ms overall deadline and 250ms reserve. The M417 test split remains prohibited.

## Gates and falsification

Mechanism pass requires all nine decisions under 6,250ms, a legal move in every case, no interrupted node memoized or represented as exact, ample-budget parity with uncapped exact minimax, and equality of complete bounded/unbounded legal action sets on fixtures. If any fails, reject and diagnose. The three diagnostic positions cannot establish strength; no statistical strength gate or promotion is attempted.

If cross-mask packing or other unguarded work still causes a ceiling violation, the hypothesis is only partially supported; report that limit and do not relax the ceiling. Do not silently relax the wall ceiling or reserve.

## Data, compute, and stopping

Reuse only M417 training/validation rows already opened for M420/M421. No new seeds, games, test split, or champion court. Freeze implementation, fixtures, source hashes, runtime, and runner before timed replay. Run focused Rust/native correctness checks first; halt timed evaluation on any correctness failure or first registered wall-ceiling violation.

## Reproduction

Build with the repository's Rust skill workflow, run the preregistered focused tests, then run the frozen M422 runner from `mitsake` with its `.venv` and `PYTHONPATH=.`. Hash the frozen inputs and outputs into the experiment analysis manifest.
