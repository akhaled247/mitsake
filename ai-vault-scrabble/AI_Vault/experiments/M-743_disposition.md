# M743 disposition: calibrated win-probability data collection failure

**Date:** 2026-11-20. **Primary family:** Evaluation, utility, and learned value/policy models. **Status:** infrastructure failure before analysis; hypothesis untested. No strength evidence.

## Outcome

M743 preregistered a three-parameter monotone probit surface for public score margin and tiles unseen, fit on train seed clusters and scored once on a held-out split. The frozen collector invoked the registered 200-game, 100-cluster seat-swapped Macondo v0.13.8 simming panel. The Macondo CGP helper terminated with process status `3221225794` (`0xC0000142`) during game index 54 (the 55th game), seed 20297107. The panel produced no final JSON. Its turn trace contains 1,301 rows over game indexes 0-54: 54 completed games across 27 full seed clusters, plus one incomplete game with 23 decisions. No prepared dataset, fitted model, coefficients, predictions, or held-out score exists.

Microsoft documents `0xC0000142` as `STATUS_DLL_INIT_FAILED`, meaning DLL initialization failed and the process terminated ([Microsoft Q&A status-code reference](https://learn.microsoft.com/en-us/answers/questions/2818743/error-0xc0000142)). This identifies the class of termination only; it does not identify which DLL or why the helper failed. The collector parent was no longer running when state was recovered, and its normal completion summary/event had not been written. Do not infer the collector's exit code from the helper code.

After disposition, one bounded smoke call using the valid `SIMMING_BOT` code on the checked-in sample opening succeeded in 4.31 seconds (`M-743_cgp_helper_smoke.json`). A preceding diagnostic call with the invalid string `macondo-simming` was rejected by the helper CLI before bot evaluation. The valid single-call success shows only that helper startup is not continuously failing; it does not reproduce or explain the original intermittent status.

The frozen one-shot rule retires all seed clusters 20297080-20297179. No restart, replacement, partial-data extraction, split adjustment, or prediction analysis is allowed. The trace is retained as infrastructure evidence only. This is not evidence for or against calibration quality. M743's focused tests and source freeze remain valid records of pre-collection feasibility, not model validation.

## Artifacts and integrity

- Registration and split: `M-743_calibrated_win_probability_preregistration.md`, `M-743_seed_split.json`.
- Freeze: `M-743_implementation_freeze.json`, SHA-256 `bba7fe48e5b19cc4a6dd1323817cd7689f45fd71cfa51b17ad7536c6479c06fa`.
- Raw turn trace: `experiments/bench-external/M-743_calibration_20297080_200games_turns.jsonl`, 1,412,988 bytes, SHA-256 `6774f3e38e250e745deb85ac4afe740ee091c5cdd13158ea6343ffa4e3aa6826`.
- Process log: `experiments/bench-external/M-743_calibration_20297080_200games.log`, 4,080 bytes, SHA-256 `1da064b19f0908b81efdeb8074d7b175d856e771289b662ad4fbb74a3aa8e7bd`.
- Integrity summary: `M-743_collection_failure.json`; append-only recovery event in `M-743_calibration_collection_events.jsonl`.
- No panel JSON or dataset exists. Do not run `m743_prepare_dataset.py`, `m743_fit_model.py`, or `m743_score_test.py` on this partial trace.

## Seed and family disposition

Retire the complete reserved block 20297080-20297179 from any later use. Next fresh Macondo seed is 20297180. The failure occurred before the registered predictive mechanism could be analyzed; it does not falsify the probit hypothesis and yields no calibration evidence. M744 moves to Root candidate generation/action support under the diversity policy. No champion, production default, EX-182 criterion, or ladder state changes.

## Continuation

Do not rerun M743 or reuse any of its seeds or partial outcomes. M744's three-family slate and Pareto support selection are recorded in `M-743_post_disposition_three_family_slate.md`; M744 is now formally disposed of with no mechanism result. M745's three-family slate selects restricted-sequence double-oracle feasibility in `M-745_post_disposition_three_family_slate.md`; its preregistration is `M-745_restricted_sequence_double_oracle_preregistration.md`.
