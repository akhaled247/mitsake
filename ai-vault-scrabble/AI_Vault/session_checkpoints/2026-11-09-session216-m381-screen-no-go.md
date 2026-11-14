# Session 216 — M-381 elapsed-compute screen no-go (2026-11-09)

## Plain-language summary

Implemented and preregistered a larger 144-call paired-sequential treatment against the unchanged 96-call uniform fixed-12 control, intended to spend the measured runtime savings from M-380 on more candidate worlds. Implementation checks passed and source/binary/opponent hashes were frozen before any M-381 panel. The fresh five-pair screen completed, but treatment did not satisfy the exact-work or elapsed-compute gates. No strength inference is valid, and the held-out confirm block was not run.

## Frozen experiment and disposition

- Screen seeds `20266794-20266798` were consumed in both arms; confirm seeds `20266799-20266818` are retired unused. Next fresh seed: `20266819`.
- Both M-310 audits passed with no exclusions or privacy violations: control 64/64 unseen checks; treatment 58/58.
- Control passed 57/57 eligible 12-root decisions at exactly 96 calls, `[8]*12` visits, zero fallback/cap.
- Treatment passed 57/58 eligible records. Seed `20266798`, decision 3 requested 144, completed 143, had one fallback, and hit the 6,000 ms cap. The frozen analyzer rejected it.
- Descriptive paired spread deltas were `[-172,+180,+112,-109,-196]`, mean `-37.0`; this clears only the registered `>-40` spread component.
- The preregistered sum gave 1,645.373 vs 2,317.323 ms/decision (ratio `1.408`), but M-382 source inspection showed `mean_search_ms_per_decision` already includes root generation, so this sum double-counted it and is invalid. The full-decision counter alone gives a post-hoc ratio of `1.346`, outside the target band. Whole-panel wall times were 435.259s and 519.347s (ratio 1.193), including Macondo/harness time.
- M-381 status: `SCREEN_NO_GO_COMPUTE_AND_EXACT_CALL_GATES`. The result does not establish strength harm or improvement.
- M-382 preregistered a same-state timing-only diagnostic. Ten states had paired96/uniform96 median full-decision ratio 1.031 (bootstrap 95% [0.919,1.231]); paired144/uniform96 1.450 ([1.115,1.765]). Root IDs matched and no calls capped. Both stage labels were invalid: `rollout_ms` copied full decision wall time, while `rootgen_ms` measured the entire PyO3 call. Only total-decision timing is valid. No strength inference.

## Validation

- Release wheel built successfully; 75 Rust library tests passed; `cargo fmt --check` passed.
- 13 focused M-381/M-378/M-379 tests passed; the full Python test run reached 100% with no failures observed (one skip).
- Native checks verified the 12-trial 144-call schedule and same-state root identity. Synthetic analyzer tests checked both schedules, exact seed cohorts, cap/fallback rejection, elapsed-compute pass/fail, low-root records, and confirm bootstrap determinism.
- `M-381_implementation_freeze.json` contains 24 SHA-256 hashes, all reverified immediately before treatment collection.
- No production default, champion, EX-182, or promotion change. No commit/push.

## Artifacts

- Protocol: `experiments/M-381_elapsed_compute_matched_paired_sequential_preregistration.md` and `.json`.
- Freeze: `experiments/M-381_implementation_freeze.json`.
- Result: `experiments/M-381_screen_results.md`, `M-381_screen_result_diagnostic.json`, and `M-381_screen_pair_analysis_error.txt`.
- Panels/traces: `experiments/bench-external/M-381_screen_control_20266794_5games.json`, `M-381_screen_treatment_20266794_5games.json`; `experiments/traces/M-381_screen_control_20266794.jsonl`, `M-381_screen_treatment_20266794.jsonl`.
- M-310 audits: `experiments/M-310_live_data_audit_20266794_M381_screen_control.json`, `..._treatment.json`.

## Exact continuation

1. Read this checkpoint and `AGENT_CURRENT.md`; treat the M-381 seeds/outcomes as closed and do not use its spread results for tuning.
2. Inspect `M-381_screen_results.md`, M-382 protocol, raw timing output, and analysis. Both M-382 stage counters are invalid; only full-decision timing remains usable. Explicit nested timers are preregistered in M-383.
3. Preregister M-383 to add non-overlapping root-generation, post-root search-work, and full-decision wall-time telemetry, with regression checks for timing boundaries. Then rerun timing on newly selected public states, not M-381 spreads or treatment trace.
4. If new game states are needed, reserve fresh seed `20266819+` in that protocol. Do not use retired confirm seeds `20266799-20266818`.
5. Keep paired-difference variance allocation and protected-incumbent selection in the diversity pool. Preserve EX-182, champion/defaults, and promotion gates.
