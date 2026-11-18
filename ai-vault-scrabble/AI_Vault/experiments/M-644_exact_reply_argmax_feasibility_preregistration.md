# M644: exact top-equity reply evaluator feasibility audit

**Primary classification:** Runtime, correctness, and measurement infrastructure. This audit tests no playing-strength mechanism and does not advance/reset the substantive-family streak.

## Question and hypothesis

M643's exact full-action one-reply evaluator materialized every legal opponent reply in Python and calculated static equity for each. The existing native candidate ranker has an `equity` mode and can return one action. Hypothesis: requesting the native rank-one equity action gives the same stable action identity and equity as independently enumerating all legal replies and maximizing the established Python equity function, while reducing median evaluator latency by at least 5x.

The native ranker is only a candidate evaluator for this diagnostic. Exact action and value parity are hard gates. A runtime win without parity is a failure. M644 does not inspect M643's partial values and does not establish that the protected-core treatment is better.

## Fixtures and frozen procedure

- Generate 12 fresh deterministic legal NWL23 board/rack fixtures from seeds **64410001-64410012**, one per seed. Play from `Game.new` with the fixed policy that chooses uniformly among the eight highest static-equity legal plays until ply 8 or later, then take the first state with bag >=10 and seven tiles on the acting rack. Apply the highest-equity legal play to obtain the reply board; sample a seven-tile rack uniformly without replacement from that public state's unseen multiset using a per-seed RNG derived from `64420001`.
- Save only fixture board, reply rack, lexicon identity, and fixture seed. No hidden rack/bag order or M643 inputs are used.
- Before evaluating either method, freeze the fixture JSON, source hashes, native binary identity, and Python/runtime metadata.
- Correctness reference: enumerate complete legal replies with both Python `generate_plays` and Rust `native_list_plays`; require exact move identity set parity. Compute each move's static equity with Python `equity`; select by `(equity, score, tie_key)`.
- Treatment: `native_rank_search_candidates(..., candidates=1, candidate_pool="equity")`. Compare move identity and Python-recomputed equity to the reference.
- Timing: one unreported warm-up per method/fixture, then five paired measurements in alternating order. Record native rank-one latency and full native list plus Python equity latency. Primary runtime metric is the median across the 12 fixture-level ratios of the two methods' median latency. No timeouts/retries or fixture replacement.

## Gates and disposition

- Exact rank-one identity and equity parity on all 12 fixtures, with full Python/Rust legal move identity parity: pass/fail correctness gate.
- Runtime feasibility passes only if median paired speedup is >=5.0x and all 12 native rank-one calls complete successfully.
- If both pass, preregister a fresh-seed M645 candidate-support experiment using the exact rank-one path and the original M643 candidate hypothesis/gates. If either fails, do not use an approximate oracle; archive and investigate a distinct exact acceleration.
- No M643 result values, rack worlds, predictions, or seeds enter M644. M643's partial values remain unanalysed. No competitive strength inference, production/default/champion change, or Macondo seed use.

## Resource and reproduction

Local fixture seeds 64410001-64410012 and rack sampling root 64420001 are reserved. The total wall budget is 900 seconds; if reached, stop and archive a feasibility failure without relaxing parity, speed, or fixture count. Reproduction commands will be recorded in the frozen implementation artifact before the audit runs.
