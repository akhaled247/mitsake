# M-290 — Soft search limit and hard return deadline

**Date:** 2026-11-04. **Lane:** chess search and real-time scheduling. **Disposition:** implement one bounded response-reserve package as EX-269; this survey does not authorize any rung claim.

## Evidence

The official Stockfish source keeps separate `optimum()` and `maximum()` search times in its `TimeManagement` interface. In the search loop, Stockfish computes a soft stopping time from the optimum and search-stability signals, then stops when that time or the hard maximum is exceeded. See the primary sources: [Stockfish `timeman.h`](https://github.com/official-stockfish/Stockfish/blob/master/src/timeman.h) and [Stockfish `search.cpp`, soft and hard stop logic](https://github.com/official-stockfish/Stockfish/blob/master/src/search.cpp#L3081-L3144).

Stockfish is GPL-licensed. This work uses only the soft-limit/hard-limit mechanism and attribution; no Stockfish code or tuning tables are copied. The useful transfer is to keep time spent improving a move separate from the deadline for returning a move.

## Transfer to Mitsake

EX-268 cooperative traversal stopped GADDAG recursion early, but the treatment still exceeded 100ms late on 6/55 decisions. Its p99 choose time was 6,155ms against a 6,100ms gate. The non-cooperative control exceeded 100ms late on 37/62 decisions, with a 21,193ms p99. Cooperative interruption helped, but returning the partial legal move still needs time for trial unwinding and Python decision completion.

Mitsake's match harness has a single 6,000ms end-to-end per-move deadline, not a chess game clock. Adapt the two-limit pattern as a fixed 5,750ms internal search cap plus a 6,000ms external return deadline. Preserve EX-268 cooperative root and reply traversal. At 5,750ms, stop adding search work, retain a legal partial root or the existing legal fallback, unwind the active trial, and return within the remaining 250ms. Keep the deadline reserve explicit in telemetry and per-turn panel metadata.

## EX-269 preregistered package

The single intervention is a **250ms finalization reserve** inside the existing cooperative deadline design. The treatment gets 5,750ms of internal search and 250ms for a legal return; the control is the EX-268 cooperative configuration with a 6,000ms internal cap. Both have the same 6,000ms total decision limit. Report search compute and end-to-end response separately because the reserve intentionally trades at most 250ms of search for deadline reliability.

Run focused tests for cap accounting, legal fallback, and parity; build the release extension and preserve full project test floors. Run screens serially. Treatment must have zero illegal/missing moves, no tile-conservation failures, at most 1% decisions over 100ms late, and p99 at most 6,100ms. A screen never clears a rung. The treatment must not be crushed; report control deadline misses as compute-mismatch evidence. Conditional confirms use the preregistered seeds only when treatment correctness and deadline gates pass. Formal promotion remains EX-182.

## Seeds and source license

EX-269 blocks `20265736-20265790` were registered in `docs/plan/benchmark-seeds.md` before the EX-269 preregistration and code. Next fresh seed is `20265791`.

No source was copied. Mechanism provenance: Stockfish developers, `timeman.h` and `search.cpp`, GPL-3.0-or-later source repository, viewed 2026-11-04.
