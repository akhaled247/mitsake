# Profile: `analyze` on `sample_opening.json` (seed 7, 5×4)

Access: 2026-10-10. Machine: Ryzen 7 PRO 8840HS, Python 3.13.14.

## Command (reproducible)

```text
cd C:\GitHub\scrabble\ai-vault-scrabble
python -m cProfile -o AI_Vault/experiments/profile_analyze_opening_after.prof -m scrabble_engine analyze --game AI_Vault/experiments/sample_opening.json --candidates 5 --trials 4
```

Baseline profile (before 2026-10-10 optimizations): `profile_analyze_opening.prof` + `profile_analyze_opening_top45.txt`.

## Invocation

| Field | Value |
| --- | --- |
| Game file | `AI_Vault/experiments/sample_opening.json` |
| Lexicon | ENABLE (`lexicons/enable1.txt`, 168,551 words) |
| Agent | `search`, seed 0, 5 candidates, 4 trials |
| Choice | `H8 PIBAL 20` (unchanged) |

## Wall time

| Phase | Before | After |
| --- | --- | --- |
| Full CLI `analyze` (includes lexicon load) | 7.138 s | 6.849 s |
| `SearchAgent.choose` only (lexicon cached) | ~1.94 s (prior probe) | **1.395 s** |
| Opponent reply generations/s (instrumented) | ~10 | **14.3** |

Lexicon load still costs ~2.0 s on first `get_cached_lexicon` in a process; repeat calls reuse the cache.

## Dominant costs (after)

1. **`generate_plays` / trie `walk` / `record`** — ~4.8 s cumtime inside `SearchAgent.choose` in the full CLI run (21 calls ≈ 1 root + 20 simulations). This is the bottleneck, not leave evaluation or sampling overhead.
2. **`score_placements` inside `record`** — ~1.57 s tottime (18,097 calls). Reduced from ~2.02 s before by skipping redundant connection checks in the generator (`enforce_connection=False`) and O(1) `Board.is_empty`.
3. **`_cross_span` scoring** — ~0.65 s cumtime (unchanged order of magnitude).
4. **Cross-check `cross_letter_mask`** — trie-based mask; no longer builds 26 strings × set lookup per empty cross cell (removed from top hot spots vs `board.is_empty` at 0.85 s before).
5. **Leave / equity / `_sample_tiles`** — not in top 25; negligible vs move generation.

## What we changed (D-008)

- `Board._placed_count` for O(1) empty/count.
- `Lexicon.cross_letter_mask` (trie) for cross-checks.
- Generator calls `score_placements(..., enforce_connection=False)` (anchors still enforced in `covers`).
- `get_cached_lexicon` for CLI loads.

## Conclusion

Optimization target confirmed: **legal move generation + scoring of candidate records**, especially repeated `generate_plays` during simulation. Rust/Go migration trigger (50 opponent replies/s) **not met** (14.3/s opening, 3.6/s after one greedy ply). Next wins: cache reply boards, share cross-mask caches across simulations, or prune simulation candidates without dropping legality checks.
