# M947 preregistration: depth-two terminal-branch specialization

## Question and scope

Does specializing the existing exact bagless terminal condition as a Rust const generic recover depth-two runtime lost to the diagnostic runtime toggle, without changing search decisions? This is a source-level efficiency experiment only. It is not a match-strength experiment and cannot promote the engine champion.

## Arms

- **Control:** M936 production terminal behavior through the current runtime `bool` path.
- **Treatment:** identical behavior with the production instantiation fixed at `true` through a const generic. The diagnostic entry point still instantiates both modes for parity checks.

The only source change between arms is this specialization in `mitsake/scrabble_native/src/search.rs`. Both use release builds with Rust 1.100.1, the same host, Python 3.12, native worker count 1, and the same compiled dependencies. NWL23, WESPA endgame mode, legacy transition, score-only inner evaluation, spread objective, uniform rack model, 12 root candidates, 8 depth-two trials, and 6,000 ms decision cap are fixed.

## Fresh position panel

Reserve seeds **9471001–9471020** for 20 NWL23 Greedy-vs-Greedy games. Capture exactly one public view per seed at ply 12; stop games earlier only if they terminate before that ply, in which case the seed is an integrity failure with no replacement. Save complete public views before timing and use those same serialized positions in both arms. These seeds are local diagnostic seeds, distinct from official match blocks.

## Procedure

For each arm and position, warm the lexicon/native caches with 2 unmeasured calls, then make 10 timed calls with an identically reset search RNG seed. Run one native search worker. Measure Python wall time around `SearchAgent.choose`; record every time, notation, completion/cap status, source and extension hashes, host, compiler, and lexicon hash. Use the same position order within each arm, with the order rotated by one position in the second arm to reduce position-order drift.

## Analysis and safeguards

Primary metric is the paired geometric mean ratio of treatment/control per-position median decision time. Report a two-sided 95% paired-seed t interval on per-position log ratios. Correctness requires identical selected move notation and completed search in all 20 positions, with no cap hits. Any missing position, extension/source mismatch, changed rules/lexicon, cap hit, or non-finite timing invalidates the panel; do not replace seeds or inspect partial results for tuning.

Retain the code specialization only if (a) the point ratio is at most **0.98**, (b) the 95% interval upper bound is below **1.00**, and (c) all correctness checks pass. Otherwise revert it. Even a pass authorizes only keeping this local optimization candidate; competitive promotion still requires a fresh, preregistered matched full-game confirmation with uncertainty and total per-game thinking-time safeguards.

## Freeze and artifacts

Freeze this protocol, `mitsake/scripts/m947_codegen_specialization.py`, the fresh position JSONL and hashes, source file hashes, binary hashes, and benchmark command before reading timing outputs. Results will be stored under `AI_Vault/experiments/M-947/`. No M946 outcome, spread, or trajectory result is part of the M947 timing analysis.
