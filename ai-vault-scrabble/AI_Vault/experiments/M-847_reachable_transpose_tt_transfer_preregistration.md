# M847 preregistration: canonical TT transfer to reachable bagless states

**Status:** preregistered before implementation or cohort capture. **Primary family:** Search structure and endgame solving; second consecutive Search experiment after M846. **Class:** local exact-search transfer diagnostic only. M846 is synthetic exploratory evidence, not confirmation.

## Hypothesis

M846 found that a value-only main-diagonal canonical key preserved legality and exact values and reduced nodes on deliberately symmetric boards, while producing no node reduction on its asymmetric fixture. The new hypothesis is that naturally reachable Scrabble endgames contain enough transposed state pairs inside exact search trees for this key to reduce work after canonicalization overhead. This is not a move-selection hypothesis; exact values and returned decisions must remain identical.

## Competing explanations

1. Reachable bagless positions contain enough symmetric subtrees for TT canonicalization to reduce nodes and process CPU.
2. Scrabble board asymmetry makes transposed states rare; node counts remain equal and key computation adds overhead.
3. Node counts fall, but per-call CPU does not because key construction/comparison costs erase the savings.
4. Any value mismatch indicates a state key omission or incorrect automorphism; stop immediately.

## Cohort and baseline

- Capture the first **8** live, reachable, empty-bag positions with at most 6 combined rack tiles, from 8 distinct local Greedy-vs-Greedy games. Use only fresh local seeds **8471001-8471032**; each seed is used once. Keep the first eligible position per game and stop at 8 positions or after the full block / 600 seconds. No replacement cohort, Macondo, official competition seed, cloud processing, or historical position reuse.
- Validate full tile and blank conservation, board/public-state integrity, legal root actions, and `sum(rack tiles) <= 6`. Freeze the complete cohort before any exact-search call.
- Baseline: existing Rust `solve_exact_endgame` / `state_key`, exact bag-empty minimax, `root_order=0`, `internal_order=0`.
- Treatment: same solver and all same state/rule/ordering fields, changing only the value-transposition key to `min(board, transpose(board))`. Keep coordinate-bearing action caches disabled. A new opt-in diagnostic API must run both arms without changing existing defaults/callers.

## Procedure and measurements

For each frozen state, call each arm once in one process. Alternate arm order by state index. Time only the native solver call with `time.process_time()` and `perf_counter()`; construct/validate the shared input before either timer. Record exact value, chosen move identity, node count, CPU/wall, board symmetry, whether each key merged a prior state, return status, and source/state hashes. Both calls must finish exactly; do not compare fallback or partial results. Persist a flushed progress row before each arm and each completed pair.

Primary mechanism metrics: (a) exact value and action parity, (b) paired node ratio, and (c) geometric mean paired process-CPU ratio. The candidate advances to an independently planned competitive-strength diagnostic only if all correctness gates pass, at least 6/8 pairs complete, at least 4/8 states reduce node count by 10% or more, the geometric CPU ratio is <=0.90, and no more than one state has CPU ratio >1.10. These are exploratory transfer gates, not promotion criteria.

## Falsification and stop rules

- Any exact-value mismatch, invalid returned move, conservation failure, source/cohort hash mismatch, or instrumentation ambiguity: stop and quarantine the comparison; no outcome-driven repair/retry.
- If fewer than 8 eligible states are captured from the full reserved block by 600s, classify cohort infeasibility, retire all 32 local seeds, and do not widen rack-size or seed filters.
- If node savings do not appear in at least 4/8, reject practical search reuse for this local bagless stratum.
- If CPU ratio exceeds 0.90, do not proceed to strength testing even if nodes fall.
- Any parent watchdog timeout retires the complete seed block and all captured partial cohort states from comparative use. Preserve progress and child lifecycle.

## Resource, freezing, and safety

Capture cap: 600s. One supervised search child cap: 240s total. No uncontrolled background process. Freeze preregistration, source, local lexicon/build identity, exact seed reservation, cohort, executable, and command before searches. Audit the selected range against forbidden competition seeds and prior experiment seeds before any game creation. Run correctness checks before collection; no test/result call after source freeze may precede cohort freeze. Never edit the frozen criteria after observing treatment outputs.

M847 code must expose a separate diagnostic function and keep the existing default search path and promotion registry untouched. If the native extension/build artifact cannot be isolated from pre-existing user modifications, stop before modifying production behavior and preserve the blocker in the disposition. No commit or push.

## Interpretation

A pass supports only compute-transfer feasibility on this frozen local bagless cohort. It does not demonstrate playing strength or qualify for the Macondo ladder. A subsequent strength claim requires a separately preregistered compute-matched whole-game comparison against credible opponents and the existing confirmation/promotion gates; M794 remains the latest valid competitive baseline.
