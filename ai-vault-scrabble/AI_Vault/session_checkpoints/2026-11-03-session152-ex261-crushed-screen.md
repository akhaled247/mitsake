# Session 152 — EX-261 treatment screen crushed

**Date:** 2026-11-03  
**Initiative:** `NWL23-MACONDO-ELITE`  
**State:** Rung 13 remains BLOCKED. EX-261 is disposed as a crushed exploration screen; no promotion.

## EX-261 outcome

The final registered treatment screen ran on seeds `20265376–20265380` against `macondo-simming`. All five games completed without truncation in 717.4 seconds. The result was 2–3, mean spread **−40.8** (95% CI **−102.39 to +20.79**), score rate **.40**. The registered crushed gate is mean `<= −40` or score rate `<= .15`; the mean crossed that gate. No matched control, exploration confirm, or conditional hasty guardrail was run.

Panel compute and model diagnostics: 57 search decisions, 53 cap hits (**.9298**), 735 full depth-2 trials, 53 fallback trials, mean search compute **6,127ms/decision** (127ms over the configured 6,000ms allowance). Inference took 104.625s across the panel. Fifty of 52 draw-conditioned updates completed all 128 particles (**96.15%**), exceeding the preregistered 90% fidelity gate. Mean ESS was about 106 per update. The harness did not expose Macondo CPU use.

The panel reported git revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the tree was dirty, so this hash identifies HEAD rather than the uncommitted implementation. The exact JSON and results are in [`EX-261 results`](../experiments/EX-261_predictive_bingo_threat_extension_results.md) and [`bench-external`](../experiments/bench-external/EX-261_treatment_screen_20265376_5games.json).

## Replay and telemetry

All five games were replayed with mirrored EX-261 kwargs, producing [`EX-261 treatment screen timelines`](../experiments/traces/EX-261-treatment-screen-20265376.jsonl) with 122 turns. No replay ended on the same spread as the live panel; mean absolute divergence was 66.2 and median was 63. Replay-level counters found 51 threat extensions in 910 trigger checks; 10 lines had all legal bingo options removed by our intervening move, and 34 extended opponent responses used seven tiles.

The panel JSON projection omitted the new threat counters, requiring aggregation from replay telemetry, and did not separately count incomplete extensions. The preregistration called for incomplete-extension reporting; this is an instrumentation gap, not a strength result. The results file records it so future panel plumbing can expose extension, closure, next-reply, and incomplete counts in the JSON directly.

## Quality gates

- `maturin develop --release` succeeded using `ai-vault-scrabble/.venv`.
- Rust release tests passed **49/49** with serial test execution. Windows/PyO3 also showed a parallel test initialization race once; `--test-threads=1` with the Python base `PYTHONHOME` passed the complete suite.
- Full Python suite passed **486 passed, 1 skipped** after the final opening-prior/effective-cap fix.
- Opening-prior EX-261 integration and EX-260 allocator focused tests passed.
- No test suite overlapped a Macondo panel.

## Seeds and routing

The two implementation-abort screen blocks `20265266–20265270` and `20265321–20265325` are retired as consumed; other old reservations through `20265375` are retired unused. Final treatment block `20265376–20265380` is consumed; all remaining EX-261 reservations through `20265430` are retired unused after the crushed gate. The next fresh seed is `20265431`.

Route to M-278: survey the next untried mechanism, register fresh seeds from `20265431`, and preregister EX-262 before implementation. Continue using the owner-approved post-EX-239 exploration lane (up to 6,000ms/decision, eight hours/hypothesis, two hours per five-game screen, four hours per paired confirm) while preserving the quality floor and frozen EX-182 promotion rule.
