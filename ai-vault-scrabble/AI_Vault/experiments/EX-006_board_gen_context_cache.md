# EX-006 — Board-static move generation context cache

**Status:** Measured performance result (no material speedup). **Verified correctness** via tests.

## Hypothesis

Search repeats `generate_plays` on the same reply board for each of four trials per candidate (five candidates → 15/21 context lookups should hit). Sharing anchors and cross-check masks across those calls should cut redundant work identified in EX-004.

**Rejected companion:** Full `(board, rack)` play-list cache — measured **0/20** rack-key collisions on seed 0 (opening and after-greedy positions).

**Rejected companion:** Top-K opponent replies by score without changing generation — still requires enumerating all legal replies; preregistered as HY-005 (speed), not run as primary experiment.

## Procedure

1. Session 3 baseline: `search_benchmark_suite_session3_baseline_2026-10-10.json` (unchanged code path before EX-006 implementation in same working tree).
2. Implement `move_gen_context.py`, lazy `Board.fingerprint()`, `SearchAgent` board copy hoisted per candidate.
3. After: `search_benchmark_suite_session3_after_board_ctx_cache_2026-10-10.json`.

Commands:

```text
cd C:\GitHub\scrabble\ai-vault-scrabble
python -m pytest -q
python -m scrabble_engine.search_benchmark --lexicon lexicons/enable1.txt --opening AI_Vault/experiments/sample_opening.json --json-out AI_Vault/experiments/search_benchmark_suite_session3_baseline_2026-10-10.json
python -m scrabble_engine.search_benchmark --lexicon lexicons/enable1.txt --opening AI_Vault/experiments/sample_opening.json --json-out AI_Vault/experiments/search_benchmark_suite_session3_after_board_ctx_cache_2026-10-10.json
```

Environment: Python 3.13.14, Ryzen 7 PRO 8840HS, ENABLE, seed 0, 5×4.

## Results

| Position | Baseline search wall (s) | After cache (s) | Reply gens/s (after) | Context hits / lookups |
| --- | --- | --- | --- | --- |
| opening_seed7 | 1.640 | 1.648 | 12.1 | 15 / 21 |
| after_one_greedy_opening | 5.778 | 6.434 | 3.1 | 15 / 21 |

Selected moves unchanged (`H8 PIBAL 20`, `7G FACT 27`). Deterministic under fixed seed (move choice); wall time varies run-to-run.

## Decision rule

Adopt only if opening search wall improves ≥5% at equal moves/stats. **Not met** — within noise.

## Conclusion

**Measured performance result:** Context hit rate ~71% as predicted, but wall time and reply gens/s are unchanged (sometimes worse on busy board). Cross-check work was already cheap vs trie walk + `score_placements`. **Unresolved hypothesis:** larger trial counts or denser boards might show a small gain; not worth further tuning without profiling.

Keep instrumentation (`board_gen_context_*` in `SearchStats`) for future experiments.
