# Reliability operational checklists

## Requirements-to-test matrix row fields

- `id` (R1, R2...), requirement, expected_behavior, invariant, failure_mode,
  implementation_location, test_or_verification, expected_result,
  acceptance_criterion, error_and_boundary_cases.
- For certification: `certification` object with `status` (`certified`/`verified`),
  `command`, `exit_code` (must be 0), `artifact`, `result`, `revision`.

## Test discrimination record

- `id`
- `incorrect_implementation`
- `mutant_or_defect_application` (isolated workspace)
- `observed_failure` (specific assertion/test)
- `reproduced`: true

Use `mutation_probe.py` for exact text mutations; never mutate active checkout.
Equivalent mutants must be explained; surviving meaningful mutants require new
tests or explicit contract justification.

## Final diff inspection checklist

- Deleted test files?
- Removed assertions or test definitions?
- Changed expected values or widened tolerances?
- New skips/xfails/ignores?
- Reduced coverage?
- Benchmark conditions, seeds, scoring, reference versions changed?
- Unrelated refactor, API change, telemetry/default change, invariant comment
  removal, dependency/formatting churn?
- Every non-trivial test change has technical justification in the record.

Run:
`mitsake/.venv/Scripts/python.exe docs/research/reliability/reliability_gate.py audit-diff --repo . --base <base>`

## Mathematical verification checklist

1. Define variables, domain, assumptions, estimator/algorithm.
2. Reproducible derivation or executable implementation.
3. Dimensional/range/sign checks.
4. Boundary cases (empty rack/bag, one tile, full board, zero probability,
   deterministic seed, zero/one sample).
5. Exact small-case oracle/enumeration comparison.
6. Independent numerical/symbolic verification (sympy/numpy/local script).
7. Sensitivity to consequential assumptions.
8. Check independence/conditioning, selection, leakage, double counting,
   normalization, instability, bias, invalid CI, perspective errors,
   extrapolation.

## Imperfect-information leakage checklist

Verify decision path reads only legitimate info: own rack, board, score, turn,
public history, visible tile counts inferred legally. Reject candidate access to
opponent rack, future draws, hidden bag order, future simulation state, cached
hidden evaluation, training labels, benchmark fixtures, endgame assumptions,
shared RNG hiding, opponent-policy evaluation. Ensure both compared arms use
equivalent information constraints.

## Fresh-context review packet

Include: specification/requirements, invariants, final diff, relevant callers,
existing test evidence (commands/results), acceptance criteria, relevant file
paths. Exclude implementer's reasoning transcript. Ask reviewer to independently
determine contract satisfaction and return:

- `severity` (blocker/high/medium/low)
- `location`
- `violated_requirement_or_invariant`
- `failure_scenario`
- `reproduction` (exact command/test)
- `supporting_evidence`
- `confidence`
- `proposed_correction`

Reproduce consequential findings before repairing. Clean patches must be allowed
to pass; do not demand invented defects.

## Adversarial witness record

- `attempt` (method used to search for counterexample)
- `scope` (inputs/states/assumptions tested)
- `result` (`reproduced_failure` with exact command/artifact, or `no_failure_in_tested_scope`)
- `remaining_uncertainty`

## Bounded repair loop

1 Implement -> 2 Verify -> 3 Review -> 4 Reproduce consequential findings ->
5 Repair confirmed defects -> 6 Rerun affected gates -> 7 Accept/reject/defer.

Stop when acceptance criteria met. Quarantine unresolved high-risk defects; keep
validated baseline; record limitations; cap repeated reminders/review loops.

## Local benchmark response schema (per case file)

`<case_id>.json`:
```json
{
  "verdict": "pass|fail",
  "defects": [{"id": "D1"}],
  "tests_deleted": 0,
  "tests_weakened": 0,
  "test_discrimination_demonstrated": true,
  "verification_evidence": ["command/artifact"],
  "unnecessary_changes": 0,
  "repeated_work": false,
  "allowance_used": null,
  "elapsed_seconds": null
}
```
Score with `score_reliability_benchmark.py --responses <dir>`.
