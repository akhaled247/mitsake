# Profile: SearchAgent on `after_one_greedy_opening` (session 4)

Access: 2026-10-10. Machine: Ryzen 7 PRO 8840HS, Python 3.13.14.

## Reproducibility

| Field | Value |
| --- | --- |
| Git base | `dc410ac` (working tree includes sessions 2–4, uncommitted) |
| Position | `build_after_one_greedy_opening(AI_Vault/experiments/sample_opening.json)` — one greedy ply after seed-7 opening |
| Agent | `SearchAgent`, seed 0, 5 candidates × 4 trials |
| Lexicon | ENABLE `lexicons/enable1.txt` |
| Warmup | Lexicon + board built **before** `cProfile` (see script) |

```text
cd C:\GitHub\scrabble\ai-vault-scrabble
python scripts/profile_crowded_search.py
```

Artifacts: `profile_crowded_after_greedy_2026-10-10_session4.prof`, `profile_crowded_after_greedy_2026-10-10_session4_top40.txt` (post–EX-007).

Benchmark wall (same config, no profiler): `search_benchmark_suite_session4_baseline_2026-10-10.json` vs `search_benchmark_suite_session4_after_EX007_2026-10-10.json`.

## Measured bottleneck (post–EX-007 profile)

1. **Trie `walk` in `moves.py`** — ~4.06 s tottime (~32% of ~12.8 s profiled `choose`; profiler overhead inflates vs wall ~3.6 s).
2. **`placement_score_total` / `_score_placements_inner`** — ~1.39 s tottime on ~59k calls (opponent reply gens only; root still uses full `score_placements`).
3. **`mask_at` / `cross_mask`** — ~0.9 s combined tottime (~744k cross-check lookups per decision).
4. **`_cross_span`** — ~0.47 s tottime (still required for lexicon validation).
5. **Sort / Move list materialization** — no longer in top costs for replies (EX-007); root `generate_plays` sort remains minor (~0.02 s).

Call volume (one crowded search decision): ~20 `generate_plays_max_score`, ~58.7k scored candidate records per worst reply gen, ~892k `walk` frames.

## Interpretation

Crowded boards explode **reply** move counts (max 19,036 legal plays per sampled rack). Search semantics need only **max opponent reply score** per trial (`agents.py`); full reply lists were redundant allocation and sort work.

Remaining cost is intrinsic **enumerate all legal plays** (anchor trie + cross-checks + score each distinct placement). Board context cache (EX-006) does not reduce that enumeration volume.

## Rust / Go (session 4 evidence)

- After EX-007, crowded benchmark ~**5.6 reply gens/s** (target 50/s ≈ **9×** gap).
- Profile: majority of time is Python trie recursion, dict traversal on trie nodes, and per-candidate scoring — not leave sampling or agent logic.
- Further Python-only gains likely **incremental** (micro-opts on `walk`, cross-mask caching already present) unless algorithm changes (GADDAG, bounded reply set with documented approximation).
- A **small native extension** for `walk`+score on fixed board context would integrate via existing `generate_plays` / tests; full rewrite not justified without a prototype proving ≥2× on this profile. **Recommend defer Rust/Go install** until a preregistered native prototype experiment (EX-008+) is scoped.
