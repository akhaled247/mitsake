# M-380 — fixed-root online allocation with end-to-end telemetry survival

## Motivation

M-378 was invalid because control and treatment searched different root sets. M-379 corrected the allocators and verified same-state root identity and exact 96-call schedules, but its fresh control panel lost all per-decision budget records in `merge_external_scores`: the row serializer copies only `_SEARCH_DIAG_KEYS`, which omitted the new field. M-310 passed, but the artifact could not establish the registered compute gate, so treatment was correctly withheld. M-380 isolates that last harness defect on an entirely fresh seed block.

## Hypothesis and fixed algorithms

Conditional on complete telemetry preservation, the same fixed-root comparison remains scientifically interpretable: stable top-12 `equity_score_union`; control `uniform_fixed12` with 8 independent worlds/root; treatment `paired_sequential_halving` on the same 12 roots with active counts `[12,6,3,2]` and shared-world rounds `[2,4,8,12]`. Both request and, when uncapped, complete 96 candidate-world calls per eligible depth-2 decision.

No algorithm changes from the frozen M-379 implementation are planned. The only new implementation change is to include `depth2_decision_budget_records` in `scripts/run_bench_external.py::_SEARCH_DIAG_KEYS`, plus a regression test proving `merge_external_scores` carries the records into each `games_detail` row. If the frozen allocator implementation requires a correctness change, stop this registration and register a new protocol first.

## End-to-end gate before collection

Before any panel, require:

1. Regression test with synthetic external game data showing `depth2_decision_budget_records` survives `merge_external_scores` unchanged into `games_detail`.
2. Synthetic full-schema panel merge and analyzer screen/confirm smokes, including eligible 12-root/96-call decisions, ineligible low-root decisions, cap/fallback failures, and bootstrap calculations.
3. Release build and repository quality floor; freeze hashes for all implementation, analyzer, test, extension, and opponent files.
4. Verify actual runner artifact paths, unique filenames, seed validity, lexicon/opponent/configuration, and M-310 commands before launching the first arm.

If any gate fails, consume no M-380 seeds and record an implementation/design failure. No outcome-driven threshold change.

## Precollection protocol clarification — analyzer identity

Before any M-380 outcomes were collected, command-path review found that the frozen M-379 analyzer hardcodes `M-379-*` panel IDs and bootstrap seed `3790001`. M-380 has its own preregistered panel IDs and bootstrap seed `3800001`. Therefore M-380 will add `mitsake/scripts/m380_fixed_root_pair_analysis.py`, preserving the M-379 analyzer's validation gates and calculations while using the registered M-380 IDs/output label and bootstrap seed. The M-379 analyzer remains unchanged. This clarification changes no hypothesis, candidate schedule, budget, endpoint, threshold, seed, or promotion rule. The M-380 analyzer hash is frozen before collection.

## Registered settings, cohorts, and decisions

All search settings match M-379: NWL23, M-357 `macondo-simming`, 12 candidates, 8 trials, depth 2, 6,000ms cap, `equity_score_union`, legacy transition, uniform rack sampling/model, max-score reply, spread objective, exact endgame threshold 6, and serial rollouts.

- Screen pairs: fresh seeds `20266769-20266773`, five games per arm. Run control first, then treatment, with identical seat assignment per seed. Two-hour cap; no retries or replacement.
- Continue only if both M-310 audits pass, both panels complete without truncation, panel `games_detail` contains all decision records, every eligible decision has 12 unique stable root IDs and exactly 96 completed calls with no fallback/cap, paired mean spread delta is greater than −40, and cap-hit fraction gap is at most five percentage points.
- Conditional confirm: fresh paired seeds `20266774-20266793`, 20 games per arm, treatment first then control, four-hour cap. Screen outcomes do not enter the confirm estimate.
- Next fresh seed after reservation: `20266794`.
- Primary confirm: paired final-spread difference treatment minus control, 20 pairs; 10,000 paired-bootstrap resamples, seed `3800001`. Signal requires mean ≥+8 and lower 95% endpoint >0 with all exact-root/call and cap gates. Harm is mean ≤−8 or upper endpoint <0. Otherwise inconclusive.
- Exploration only. No champion/default/EX-182 change. Independent confirmation remains mandatory for any strength signal.

## M-379 seed disposition

M-379 control games consumed screen seeds `20266744-20266748`, but its panel artifact dropped the per-decision records. Do not run treatment on those seeds. Retire `20266745-20266748` as unmatched control outcomes and retire conditional confirm `20266749-20266768` unused. M-380 starts at `20266769`.

## Implementation freeze (2026-11-09)

All preregistered precollection gates passed. Added the merge whitelist entry and exact record-preservation regression. Added the dedicated M-380 analyzer after the clarification above; M-379 behavior remains frozen. Synthetic panels built with the real `merge_external_scores` function passed screen and confirm analysis, including eligible 12-root/96-call schedules, low-root reporting, cap/fallback rejection, and deterministic 10,000-resample bootstrap at seed `3800001`.

Validation: Rust library 74 passed; `cargo fmt --check` passed; focused Python 20 passed; full Python suite 571 passed, 1 skipped (427.40s); `maturin build --release` succeeded. Because this checkout has no virtualenv and the installed extension was stale, tests loaded the built wheel from an isolated `%TEMP%` target; the global Python installation was not changed. Rust tests passed with explicit `PYTHONHOME` and `PYO3_PYTHON` for the Windows Store Python runtime. Twenty-one source, wheel, and opponent artifact hashes are in the JSON freeze manifest. No M-380 game data collected.
