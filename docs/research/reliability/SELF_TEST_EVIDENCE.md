# Reliability toolkit self-test evidence

Date: 2026-12-26. All tests used synthetic temp fixtures outside the engine
checkout and the project venv Python (`mitsake/.venv/Scripts/python.exe`).

## reliability_gate.py

- `check-matrix matrix_ok.json --require-complete` -> exit `0`, `{"ok": true, "errors": []}`.
- `check-record record_ok.json` (tier 2 with complete matrix, discrimination,
  review, diff audit) -> exit `0`, `{"ok": true, ...}`.
- `check-record record_stale.json` (evidence revision mismatch) -> exit `1`,
  error: `claims[0] (Compiles) evidence revision 'old' != record revision 'sha1' (stale evidence)`.
- `check-record record_incomplete.json` (missing matrix certification) -> exit
  `1`, error: `requirements_matrix: requirements[0] (R1) lacks certification evidence`.
- `audit-diff --repo repo2 --base <base>` on synthetic diff that deleted
  `extra_test.py` and removed assertions -> exit `2`, findings include
  `deleted_test_files` and `removed_assertions`.
- Same audit with `--justification just.txt` -> exit `0`, `justified: true`
  (findings still reported for human review).

## mutation_probe.py

Synthetic repo: `calc.py` (`return a + b`) and `test_calc.py` asserting
`add(2,3)==5`; mutations: operator flip (should be detected) and commutative
rewrite `return b + a` (equivalent, should survive).

- Run result: `mutants_generated=2`, `mutants_detected=1`,
  `mutants_survived=1`, `mutants_not_applied_or_error=0`, exit `0`;
  `caught_operator: detected (exit=1)`, `survived_cosmetic: survived (exit=0)`.
- Verify after run: `git -C repo_mut3 status --short` empty (active repo
  unchanged; mutation only in detached temp worktree).
- During self-test, two real bugs in the probe were found and fixed:
  1. Windows CRLF translation corrupting mutated bytes; fixed with byte-exact
     write/read restoration.
  2. Stale Python `.pyc` cache across same-size/same-second mutations; fixed by
     `PYTHONDONTWRITEBYTECODE=1` in test subprocess environment. Retested above.

## score_reliability_benchmark.py

Synthetic responses matching all 6 cases in `benchmark_cases.json`:
`responses_evaluated=6`, `verdict_accuracy=1.0`, `defect_detection_rate=1.0`,
`clean_false_positive_cases=0`, `regression_retention_rate=0.1667` (5 defective
cases deliberately marked weakened test and only clean case retained; verifies
metric computation), exit code 0.

## Caveats

These fixtures prove the local scripts execute and discriminate basic cases;
they do not establish model-wide DeepSeek failure rates or frontier equivalence.
Run the small benchmark on held-out variants before claiming intervention
benefit.
