# Session 213 checkpoint — M-379 telemetry failure, M-380 registered

## Verified state

- Authoritative objective remains NWL23 Macondo competitive research; Rung 13 is blocked and EX-182 remains the promotion court.
- M-379 implementation itself passed its frozen tests/build/quality floor. Its control screen completed five games on seeds `20266744-20266748`; M-310 passed 54/54 unseen checks with zero privacy violations.
- M-379 is a harness evidence failure: `play_search_vs_macondo` produced per-decision records, but `merge_external_scores` omitted `depth2_decision_budget_records` from `_SEARCH_DIAG_KEYS`. The resulting panel had zero such records across 54 search turns. Treatment was not run; no paired effect or strength inference exists.
- Retire unmatched M-379 seeds `20266745-20266748` and conditional confirm `20266749-20266768`. Do not retry or reconstruct this cohort.
- M-380 preregistration is complete before code: `experiments/M-380_fixed_root_telemetry_survival_preregistration.md` and `.json`. It authorizes only the merge whitelist addition and regression test, reusing frozen M-379 algorithms. Fresh screen seeds `20266769-20266773`; conditional confirm `20266774-20266793`; next unreserved `20266794`.
- No production defaults, champion, EX-182, or Git history changed. Preserve all existing dirty/untracked workspace state.

## Next actions

1. Inspect `_SEARCH_DIAG_KEYS` and `merge_external_scores` in `mitsake/scripts/run_bench_external.py`, plus focused coverage in `mitsake/tests/test_bench_external.py`.
2. Add only the missing key and a regression test that records survive unchanged into `games_detail`.
3. Run the M-380 preregistered test, merged synthetic-panel/analyzer screen and confirm smokes, release build, and full quality floor. Verify runner artifact paths and M-310 audit command; freeze and recheck implementation hashes.
4. Only if every precollection gate passes, collect the M-380 control screen then treatment on `20266769-20266773`. M-310 and the frozen M-379 analyzer gates must pass before any conditional confirm.
5. Preserve complete arm artifacts. No retry/replacement, no M-379 seed reuse, and no champion/default changes.

## Reproduction / source pointers

- M-379 disposition: `experiments/M-379_fixed_root_equal_budget_results.md`.
- M-380 protocol: `experiments/M-380_fixed_root_telemetry_survival_preregistration.md` and `.json`.
- Current M-379 analyzer: `mitsake/scripts/m379_fixed_root_pair_analysis.py`.
- Panel runner merge and test: `mitsake/scripts/run_bench_external.py`, `mitsake/tests/test_bench_external.py`.
