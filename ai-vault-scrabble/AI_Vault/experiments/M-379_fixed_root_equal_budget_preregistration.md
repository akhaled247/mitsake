# M-379 — fixed-root equal-budget online paired sequential test

## Question and causal hypothesis

M-378 showed that `equity_score_union` can return up to 24 distinct moves. Its paired-sequential path truncated to 12 while uniform control retained the full union. M-379 fixes this specific confound and tests whether paired shared-world elimination changes online playing strength when both allocators evaluate the same 12-root candidate set at the same requested evaluation count.

**H1:** At each eligible depth-2 decision, fixed-root independent uniform and paired sequential both evaluate the same 12 candidate roots using exactly 96 completed candidate-world evaluations. Under that matched work, paired sequential improves game spread against the frozen M-357 `macondo-simming` configuration.

**Falsification:** The strength hypothesis is unsupported if the fresh 20-pair confirm fails its effect/interval gate. The comparison is invalid if root count/identity, requested or completed evaluation count, M-310 integrity, panel settings, seat matching, or cap-hit symmetry fails.

## Frozen arms and common settings

- **Control allocator:** new experimental `uniform_fixed12`; the `equity_score_union` root union is frozen by stable equity ranking to the first 12 roots, then 8 independent opponent-rack worlds are sampled separately per root. Total: 96 candidate-world evaluations per eligible decision.
- **Treatment allocator:** `paired_sequential_halving`; use the same 12-root list and share each sampled rack world across active roots. Stage active counts `[12,6,3,2]` and additional shared-world rounds `[2,4,8,12]`; each stage costs 24 candidate-world evaluations, total 96.
- Both arms use NWL23, M-357 `macondo-simming`, depth 2, 6,000ms cap, 12 candidates, 8 trials, `equity_score_union`, legacy transition and utility, max-score reply, uniform opponent-rack model, spread objective, exact endgame threshold 6, and all other frozen EX-182-derived settings. No production defaults or champion settings change.
- The control mode must be a new explicit allocator identifier restricted to this exact court. Existing `uniform` behavior remains unchanged. The M-378 allocator remains frozen and untouched.

## Decision-level measurement and correctness

Before collecting any game, add per-search-decision records to the panel artifacts containing: allocator, number of generated/frozen roots, stable root identities, candidate visit counts, requested candidate-world calls, completed full calls, fallback calls, cap-hit flag, and decision time. Preserve these records in `games_detail`; no hidden rack is needed for this audit.

Correctness gate: deterministic Rust/PyO3 tests establish that (a) the same legal state produces the same stable 12 root identities for both allocators, (b) each allocator requests exactly 96 calls, (c) control completes 8 calls for every root, and (d) treatment completes the registered `[2,4,8,12]` shared-world rounds and visits the expected survivors. A real-panel-schema analyzer smoke must pass on synthetic artifacts before the source freeze. M-310 audits remain mandatory for both game arms.

An eligible decision is a nonterminal search decision where at least 12 legal candidates exist and the depth-2 allocator runs. Fewer than 12 legal roots, exact-endgame turns, and explicitly logged fallbacks are reported separately and excluded from the per-decision 96-call assertion; they are not silently dropped from games or strength outcomes. Any cap interruption during an eligible decision invalidates the strict exact-call check and is separately counted.

## Preregistered cohort, gates, and analysis

- Screen: five paired fresh seeds `20266744-20266748`, one game/arm/seed, identical seat per pair. Run fixed-root control first, treatment second. Maximum two hours total. No retries or replacements.
- Continue only if both M-310 audits pass, all 10 panels games complete without truncation, every eligible decision has 12 roots and exactly 96 completed calls in both arms, paired seat assignments match, neither arm is clearly crushed (paired mean spread delta > −40), and cap-hit fractions differ by at most five percentage points.
- If screen passes, confirm on fresh paired seeds `20266749-20266768`, 20 games per arm, reverse panel order (treatment then control), four-hour cap. Screen outcomes are excluded from confirmation.
- Primary confirm metric: paired per-seed final spread delta (treatment minus control); 20 pairs; paired bootstrap 95% interval, 10,000 resamples, seed `3790001`.
- Exploration signal requires mean delta ≥ +8 and bootstrap lower endpoint > 0, with exact eligible-decision call/root gates satisfied and cap-hit fraction gap ≤ five percentage points. Harm is mean ≤ −8 or bootstrap upper endpoint < 0. Otherwise inconclusive.
- Report W-D-L, score rate, each seed/seat/spread, eligible and ineligible decision counts, per-decision root identities/visits/calls/timing, cap hits, panel wall time, M-310 audit and all exclusions.
- No promotion or production adoption. Any signal requires a separate independent fresh confirmation and the authoritative EX-182 ladder.

## Seed provenance

M-378 screen seeds `20266719-20266723` are consumed. Its conditional block `20266724-20266743` is retired unused after the compute-parity failure and candidate-set confound. M-379 receives fresh screen seeds `20266744-20266748` and conditional confirm seeds `20266749-20266768`. The next unreserved seed is `20266769`. Register before any M-379 source changes or panel collection.

## Diagnosis that motivated the change

In `scrabble_native/src/search.rs`, `rank_search_candidates` with `equity_score_union` merges up to 12 equity-ranked and 12 score-ranked actions. The M-378 uniform allocator retained the union, while any named non-uniform allocator followed `if depth2_allocator != "uniform" { ranked.truncate(candidates); }`. This explains M-378's 7,784 vs 5,376 completed trial counters. The frozen M-378 analyzer also looked for `search_candidates`/`search_trials`; panel JSON contains `candidates`/`trials`. These are confirmed source/schema defects, not post-hoc threshold changes.
