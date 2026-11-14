# M532 preregistration: deterministic inference-budget controls for Macondo helper

**Date:** 2026-11-13. **Class:** bounded helper engineering and fixed-position feasibility; no game-strength inference.

## Hypothesis

The Macondo v0.13.9 `SIMMING_INFER_BOT` cannot currently be compared fairly at the EX-182 3s move context because the CGP helper leaves inference at a 20s wall default and does not expose the version's deterministic leaf budget, tau, or mini-sim iteration cap. Passing the existing `InferenceBudget` setting through an opt-in helper interface should bound inference work reproducibly while preserving existing behavior when the new variables are absent. The inference stage may still consume too much of the 3s decision and starve subsequent move search; this experiment tests that risk rather than assuming it away.

## Frozen intervention and procedure

- Build an isolated Macondo v0.13.9 helper source tree under `mitsake/cmd/macondo-cgp-bot-v0.13.9-budgeted/`; do not change the default helper or product ladder.
- Add optional environment controls for `InferenceBudget`, `InferenceTau`, and `InferenceSimIters`, with strict validation and absent-variable parity to the existing helper. Budget and wall-time modes are mutually exclusive; M532 exercises deterministic leaf-count budget only.
- Run compile/unit parsing checks, then use the frozen M531 CGP, helper/runtime, fixed seed, and one thread. Sequentially run `SIMMING_INFER_BOT` with leaf budgets 0 (default), 50, 100, and 200, three repeats per setting, each under a 15s process timeout and 240s combined cap. No retries or state changes.
- Record move, elapsed wall, exit/error, and repeat action agreement. Confirm that budgeted runs return within the 3s move context; record any move-search deadline/fallback symptoms. Do not infer strength from the chosen move.

## Gates

The helper-integration gate requires absent controls preserve baseline behavior, invalid values fail closed before playing, and code compiles. The timing-feasibility signal requires all nine budgeted calls to return within 3s and at least 2/3 identical moves within each fixed-budget group under fixed seed/thread settings. A failure means no fresh strength panel using these settings; select another bounded configuration only under a new preregistration. Passing authorizes a separate pilot to choose an equal-compute inference budget and verify game-phase tail latency, followed by a fresh competitive preregistration. No EX-182, champion, or opponent inventory change.

## Artifacts

- Isolated helper source: `mitsake/cmd/macondo-cgp-bot-v0.13.9-budgeted/`
- Fixed-position runner: `mitsake/scripts/m532_macondo_inference_budget_probe.py`
- Freeze: `M-532_implementation_freeze.json`
- Results: `M-532_macondo_inference_budget_probe.json`
