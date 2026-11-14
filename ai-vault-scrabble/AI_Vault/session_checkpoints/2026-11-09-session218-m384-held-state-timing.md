# Session 218 — M-384 held-state timing diagnostic

## Verified state

- Champion/default/EX-182 unchanged; rung 13 remains blocked.
- M-381's registered `1.408` sum overlaps `_choose_impl` full-decision wall time and the entire PyO3 native call. One treatment decision capped at 143/144. No matched-compute or strength inference; confirm seeds `20266799-20266818` remain retired.
- M-382's valid full-decision ratios were paired96/uniform96 `1.031` (bootstrap 95% `[0.919,1.231]`) and paired144/uniform96 `1.450` (`[1.115,1.765]`). Its `rollout_ms` and `root_gen_ms` stage labels were both invalid.
- M-383 implemented nested root-movegen, native-call, and full-`choose` timers plus residual checks. Release build, Rust 75/75, focused Python 81/81, full Python 582 passed/1 skipped, and fmt all passed. No panel timing or strength collection.

## M-384 outcome

Preregistered, then froze the M-377 trace/audit, M-383 source/extension, M-384 script/protocol, and lexicon before warm-up. Ten M-377 public positions not used in M-381/M-382; three arms, three repetitions, balanced order. All 12 root IDs matched; every scheduled call completed; no cap/fallback.

- Paired96/uniform96 median full-decision ratio `0.952`, descriptive bootstrap 95% `[0.916,1.023]`.
- Paired144/uniform96 `1.462` `[1.365,1.514]`.
- Root-movegen ratios `0.991` and `0.984`; paired144 native-post-root ratio `1.514`.

The extra 48 calls increase native post-root time; root-movegen remains near parity. This is a timing mechanism result only. Raw rows, analysis/hash manifest, protocol, and freeze are in `experiments/M-384_*`.

## Active continuation — M-385

M-385 is preregistered in `experiments/M-385_low_budget_paired_racing_preregistration.md` and `.json`. It compares four methods on the 40 reused public M-377 development roots: independent/paired uniform and independent/paired sequential halving. All arms have exactly 96 discovery calls; racing uses active counts `(12,6,3,2)` and rounds `(2,4,8,12)`. Each root has 256 independent shared holdout worlds. Reuse is exploratory only, not confirmation; no game seeds are used.

Implementation is in `mitsake/scripts/m385_low_budget_paired_racing.py`; the schedule smoke test is `mitsake/tests/test_m385_paired_racing.py` (1 passed). Pycompile passed. No root evaluation has yet occurred.

Next:

1. Fix any final script issues and run schedule/provenance checks without search evaluation.
2. Freeze the M-377 trace/audit, M-377 helper script, M-385 runner/test/protocol, M-383 code and extension, and NWL23 lexicon in `M-385_implementation_freeze.json`.
3. Execute only after the freeze. The script writes a `.progress.jsonl` journal; interrupted root starts are not retried.
4. Analyze the preregistered primary paired-sequential minus independent-uniform regret with the existing `-2` point and upper-CI gate. Reused roots do not support independent confirmation or competitive strength.

Next fresh strength seed remains `20266819`. Keep champion/default/EX-182 unchanged; do not commit or push.
