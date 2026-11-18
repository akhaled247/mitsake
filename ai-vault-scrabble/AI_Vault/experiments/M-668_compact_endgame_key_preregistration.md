# M668 preregistration: compact exact-search tile-multiset keys

**Date:** 2026-11-16, after M667 held-out disposition and post-disposition slate.  
**Primary family:** Runtime, correctness, and measurement infrastructure (streak 1).  
**Secondary family:** Search structure and endgame solving.  
**Status:** selected; prototype is isolated and disabled from production search.

## Hypothesis

Mitsake's exact-search `StateKey` sorts and allocates `Vec<String>` values for each player's rack and the bag at every transposition-table key construction. Replacing these multiset fields with exact fixed-size per-tile count arrays will reduce key-construction plus table-probe time by at least 20% on representative endgame snapshots, without merging distinct game states. This could improve the feasibility of the threshold-8 endgame search, but it does not predict a strategic strength improvement by itself.

## Treatment, baseline, and correctness

- **Baseline:** current `state_key` representation in `mitsake/scrabble_native/src/endgame.rs` (board byte array, sorted rack/bag token vectors, and the existing scalar/endgame fields).
- **Treatment:** isolated compact key prototype with `[u8; 27]` counts for each rack and bag, plus the same board and all other identity fields. Each byte is an exact count, including blanks as a separate tile class; no probabilistic hash-only equality is allowed. The existing exact `StateKey` remains the production table key during this experiment. The gate concerns per-key heap allocations/bytes and measured construction/probe time; the compact struct's inline byte size may increase slightly.
- The compact representation must distinguish every tested change to tile multiset, blank count, board, player to move, root perspective, score pair, consecutive-zero count, end reason, game mode, and lexicon generation. Rack and bag order must be irrelevant.
- Both representations are fed the same fixed snapshots and equivalent `HashMap` insert/probe workload in the same Rust process. Report key-build/hash/probe elapsed time and key sizes; do not infer full solver speed from this microbenchmark.

## Experiment and gates

Use deterministic synthetic bag-empty snapshots from the existing Rust exact-endgame test fixture; no Macondo game seeds or labels are used. Freeze a set of 16 variants before timing. Run 20 warm-up passes, then 30 paired timing repetitions of 100,000 construction/hash/probe operations per representation, alternating order by repetition. Primary comparison is the median paired ratio `baseline_ns / compact_ns`.

1. **Correctness gate:** all distinct-state and permutation invariants pass; compact and baseline maps return identical values for every fixture; the existing exact endgame/alpha-beta tests pass unchanged.
2. **Mechanism gate:** median paired ratio is at least **1.20** and treatment constructs no per-key heap storage for the tile multiset fields. If the timing ratio is below 1.20, report the mechanism as not practically supported and stop before production integration.
3. A positive microbenchmark only authorizes a separately frozen full-search integration probe. It does not authorize a default change, strength claim, or champion promotion.

No timing thresholds, fixtures, or correctness rules may change after results are observed. The prototype must not be used by production agent defaults during M668. Preserve the current exact search as the reference.

## Falsification and limits

The mechanism is falsified for this design if exact key parity fails or median paired speedup is below 1.20. If key construction improves but a later full search does not, attribute the failure to lookup locality, move generation, transposition hit rate, or other solver costs rather than claiming an endgame acceleration. The benchmark is a controlled representation microbenchmark; only a separate frozen solver-level study can establish nodes/second or decision-deadline benefit.

## Source-level transfer

M668's transfer notes and competing candidates are in `M-667_post_disposition_three_family_slate.md`. The compact tile-count representation is independently derived from Scrabble's finite tile multiset. No Stockfish or Macondo code is copied. Their publicly documented transposition-table and endgame mechanisms motivate the question only.
