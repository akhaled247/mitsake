# M801 disposition: exact chance aggregation passed parity; no fixed-budget gain

**Status:** exact-value correctness passed; preregistered practical mechanism gate failed. Opt-in only, no strength inference or promotion.

## Tier 1 correctness

Focused Rust test `peg1_duplicate_draw_aggregation_preserves_exact_candidate_values` passed. It compared physical-instance and grouped weighted evaluations for two legal root candidates, both a duplicate-face-plus-blank pool and an all-distinct pool. Candidate expected values matched within 1e-12; the test exercised native PEG transitions and tile conservation. The M801 runner's preflight passed and the frozen extension/agent route executed both arms.

## Tier 2/3 results

- Eight fresh positions captured on fixed local seeds 8010001-8010008; 16/16 paired decisions returned without exceptions. Candidate support matched 8/8. No action mismatch was observed, but both arms were incomplete, so those actions are fallback/descriptive only.
- Seven positions had duplicate faces (gate: at least six). Unique face counts were 4-8 of eight physical outcomes.
- At the equal 6,000ms cap, treatment completed no more physical-equivalent finalist/world mass than control on any position. Median completed-mass ratio was 1.00; median mass-per-node ratio was 0.962, below the 1.25 gate. All arms hit the cap and zero pairs completed the full world set.
- No Macondo, official match seeds, or competitive outcomes were used.

## Interpretation

The exact probability identity is verified, but the tested integration did not improve useful work at the current budget. Source inspection explains the null result: PEG evaluates finalist worlds sequentially, `bounded_peg_iterative_tt` returns `None` when a later iteration is interrupted instead of returning an earlier completed depth, and a world is counted only after its full continuation returns. The cap therefore abandons work within an unfinished world before the grouped loop reaches duplicate faces; skipping later duplicates cannot save work it never reaches. This is evidence for a search scheduling/partial-value bottleneck, not a failure of the exact aggregation identity. Do not tune or rerun M801 seeds.

## Next research question

Test whether equal-depth round-robin scheduling across all finalist × unique-world pairs can complete a common shallow horizon before spending time deepening any one pair, preserving a full probability-weighted candidate value at the last horizon completed everywhere. This is a new search architecture, not another grouping variant. It needs exact full-horizon parity, interruption tests, explicit candidate-support parity, equal compute, and fresh legal one-bag positions. Do not compare root candidates evaluated at different horizons. See M801 preregistration amendment, source freeze, result JSON, and source transfer note.

Reproduction: from `mitsake/`, use `.venv/Scripts/python.exe scripts/m801_exchangeable_draw_aggregation.py --preflight` and the same command without `--preflight`. Focused Rust parity: from `mitsake/scrabble_native/`, set `PYTHONHOME` to the installed Windows Python 3.13 directory and run `cargo test --lib peg1_duplicate_draw_aggregation_preserves_exact_candidate_values`.
