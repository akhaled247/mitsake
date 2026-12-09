---
title: Native endgame pruned-trie bounded timing screen
audience: agent
agent_load: default
date: 2026-12-07
---

# Preregistration: native per-solve endgame trie pruning

This is a new, separate local diagnostic cycle following the completed Python completeness/count diagnostic. It does not revise that diagnostic or any closed exact-search screen. It does not change the production default, champion, or process-global trie. No game, Macondo process, benchmark panel, official seed, or NWL23 transfer is part of this screen.

## Hypothesis

At bag-empty exact endgame states with at most six combined rack tiles, a temporary native trie containing a conservative superset of words formable from the current board and both racks can reduce exact move-generation and solve wall time enough to repay its per-solve construction cost.

The earlier Python diagnostic established that every full-trie legal-play word was included for both players on eight frozen M951 states, and that the sets were small. It did not measure solve time. The pinned Macondo v0.13.9 word-prune path is a behavioral reference only; no GPL code or NWL23-derived asset is copied.

## Candidate boundary

- Implement a Rust-only helper that marks words reachable along board rows and columns using the combined rack inventory, then copies only marked terminal paths into a temporary `Trie`.
- On an empty board, return the full trie unchanged (no pruning).
- Use the temporary trie only for this diagnostic solve. Never replace, mutate, or reinitialize the process-global trie.
- Add a research-only native binding for the existing bounded exact solver that constructs and uses the temporary trie. Existing production search and defaults remain unchanged.
- Candidate wall time includes native prune construction, exact solve, and wrapper overhead. Control wall time includes the same state decoding and full-trie solve path. Report the solver's internal elapsed time separately, not as the primary metric.

## Frozen cohort and arms

Use the same eight frozen M951 public bag-empty states recorded in `2026-12-07-endgame-pruned-word-graph-preregistration.md`; no new state or seed is selected.

- Control: existing full process-global trie, `native_solve_exact_bounded_diagnostic` settings fixed at RNG 0, max combined rack tiles 6, 5000 ms solve cap, `root_order=0`, `internal_order=0`, `streaming=false`, `tt_action_ordering=false`, fallback policy 0, and no preservation of an incomplete root action.
- Treatment: same state and settings, using the per-solve Rust pruned trie.
- Five paired AB/BA repetitions per position. Record raw arms, construction time, total wall time, solver elapsed time, nodes, completion, fallback, exact score difference, and selected legal action.
- A timeout, incomplete solve, fallback, or error is an integrity failure; do not classify missing results as a speedup.

## Correctness gates

1. The preceding independent Python overlay already passed full-trie legal-word coverage on all eight frozen root states. Rust unit fixtures additionally require full/pruned native legal-play action-set parity for both racks.
2. On every paired solve, treatment and control must both complete with no fallback and match exact score difference and selected legal action.
3. Rust unit tests cover empty-board no-prune, normal tiles, blanks, fixed board letters including board blanks, both-rack root legal-play parity, and retention of rack-only words that may connect through a perpendicular word.
4. The process-global trie generation and contents remain unchanged across treatment calls.

## Frozen timing gates

Primary: geometric mean of the eight per-position median **total wall-time** treatment/control ratios, including candidate construction. Require **<= 0.90**, paired bootstrap 95% CI upper bound **< 1.00**, and worst-position median ratio **<= 1.25**. Also report construction and solver-only ratios separately. These are local exact-solve diagnostic metrics, not `Moves/Sec`, Win Rate, a Macondo comparison, or production evidence.

If any correctness/integrity gate fails or any primary timing gate fails, classify **NO_CANDIDATE**. Do not retune this algorithm on the same cohort. No production/default change or champion promotion follows from a pass; any promotion requires a separate adoption route and strength evidence.

## Tests and boundaries

- Run Rust unit tests and the Mitsake Python suite after rebuilding the native extension from the candidate source.
- Do not run `benchmarks/benchmark.py`: it starts games and the active local route excludes games, Macondo, and seed use. The preregistered paired bounded solve is the only runtime screen in this cycle.
- Never use the retired M958/M959 blocks or reserve/use the next official seed (`20299175`).
- Preserve all pre-existing dirty files. Do not commit or reset unless the repository's strict gate is met; no performance improvement claim is possible from the local diagnostic alone.

## Artifacts

- Rust implementation and native diagnostic binding in `mitsake/scrabble_native/`.
- Python runner: `mitsake/scripts/endgame_pruned_trie_native_screen.py`.
- Focused tests: `mitsake/tests/test_endgame_pruned_trie_native_bridge.py`, `mitsake/tests/test_endgame_pruned_trie_native_screen.py`.
- Raw paired results: `session_checkpoints/2026-12-07-endgame-pruned-trie-native-profile.jsonl`.
- Results checkpoint: `session_checkpoints/2026-12-07-endgame-pruned-trie-native-profile.md`.
- Route/task/research pointers: `AI_Vault/AGENT_CURRENT.md`, `TASK.md`, `RESEARCH_LOG.md`, `tasks/todo.md`, `docs/plan/mitsake-integration-efficiency-gap-matrix.md`.

## Recorded outcome (frozen gates unchanged)

Status **NO_CANDIDATE**. Integrity: 80/80 complete; fallback 0; exact score-diff and legal-action parity 100%. Primary total-wall geomean of 8 position-median ratios **1.5242954524708163**; paired bootstrap 95% CI **[1.0200571147049422, 2.3996845539974636]**; worst-position median **4.820991754125784**. All three primary gates FAIL (geomean<=0.90; CI upper<1; worst<=1.25). Secondary solver `elapsed_ms` geomean **0.7009514900066603**, CI **[0.5840510478015732, 0.8031810620052069]**; nodes geomean **1.0**. Construction (`prune_build_ms`) and `pruned_node_count` ratios undefined because control medians are 0. Do not retune on this cohort. No production/default/global-trie change, commit, game, Macondo, benchmark, or official seed.
