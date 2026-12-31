# Harness evaluation suite

This area adds deterministic checks for the new harness capabilities without
turning the main research loop into a fixed benchmark target:

- `harness_eval.py` — isolated unit tests + live known-answer retrieval checks +
  compactness measurements + position-lab safety/split checks.
  - Outputs JSON; optional `--out docs/research/harness/evaluation/latest_results.json`.
  - No LLM calls and no writes to research artifacts.
- `autonomy_first_eval.py` — matched workflow cases for lightweight exploration
  capture, mechanism reconsideration, seed lifecycle automation, support
  discoverability, bounded history retrieval, strict confirmation/contamination
  preservation, and measured instruction-surface reduction.
  - Outputs JSON; optional `--out docs/research/harness/evaluation/autonomy_first_results.json`.
  - Uses isolated fixture ledgers/artifacts; no real seed or engine mutation.

Existing complementary evaluations (reused, not duplicated):

- `docs/research/reliability/benchmark_cases.json` +
  `score_reliability_benchmark.py`: test discrimination, defect/counterexample
  detection, clean-case false positives.
- `docs/research/discovery/evaluation/`: deterministic hidden-information/EVSI
  known-answer task and cross-domain transfer proposal scoring with blinded
  qualitative judge (results and limitations in `EVALUATION_REPORT.md`).
- `docs/research/persistence/test_supervisor.py`: continuation/fault state
  machine mocks.
- `observability/tests/test_observability.py`: dashboard parsers/collectors HTTP/
  security tests.
- `docs/research/tools/tests/` and `docs/research/discovery/tests/`: isolated
  known-answer tests for the deterministic tools.

Run:
```powershell
mitsake\.venv\Scripts\python.exe docs\research\harness\evaluation\harness_eval.py --out docs\research\harness\evaluation\latest_results.json
```
