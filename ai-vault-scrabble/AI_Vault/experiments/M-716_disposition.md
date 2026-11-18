# M716 disposition: context-by-action value model

**Date:** 2026-11-17. **Primary family:** Evaluation, utility, and learned value/policy models (streak 1). **Status:** inconclusive; no advancement.

## Result

The frozen contextual ridge model's simple regret minus static equity was **-0.748 points/root**, with a 95% root-bootstrap interval **[-2.378, +0.669]** across 20 fresh roots. The preregistered advancement gate required a mean <= -1.0 and an interval upper endpoint below zero; both failed. The evidence-against gate (interval lower endpoint >0) also failed. The result is therefore inconclusive, with a favorable point estimate but no supported improvement claim.

The contextual model's paired regret difference versus frozen additive M714 ridge was **-0.075 points/root**, bootstrap 95% **[-0.215, 0.000]**. This is descriptive mechanism evidence only; it does not override the primary gate. Mean regrets were 1.036 contextual, 1.111 additive, and 1.784 static equity. Oracle match rates were 80%, 70%, and 60%, respectively. Contextual inference p95 was 0.559ms and passed the separate 100ms guard.

The reference was the best of the same 12 frozen candidates under 128 common worlds/action and the frozen local depth-2 evaluator. It is neither a full-legal oracle nor game strength evidence. No SearchAgent integration, Macondo match, default change, champion change, or EX-182 promotion follows.

## Integrity and execution history

- M716 implementation freeze: `69a987ae5d4ffdc86ecae68905fc82f6011726da202b7bcf4f878c5a87a96d95`; cohort: `88cefd2c8924b3e160986394a472a173b1f58d8eefbc8995b10462b451d3b8e2`.
- A pre-result schema correction changed the runner's model-freeze field lookup. It is recorded in `M-716_pre_result_runner_correction.json` (SHA-256 `c2a4183be95ac00506303d5d9d71c177ea8c6175294f70e6e1c48117a2b7cfa6`); the record binds the original freeze, corrected runner, and frozen cohort. No criteria, cohort, or model changed; no outcomes were examined before the correction.
- An initial launch used the global Python interpreter, whose stale native extension rejected the runner's argument list before native evaluation. No reference call completed and no values/labels were examined. The empty stream is retained as `M-716_target_rows_attempt01.jsonl`. The frozen `mitsake/.venv` interpreter and its hashed native binary then completed all 20 roots (30,720 reference calls) in 483.58 seconds; all root rows were flushed durably.
- Result, correction, runner, row-stream, model, and cohort checksums linked and verified. `m716_analyze.py` reported integrity PASS; all 20 roots, 12 actions/root, and 128 evaluations/action passed audit. The frozen bootstrap used seed 7160001 and 10,000 replicates. No seed or threshold change occurred.
- Reproduction: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m716_run.py`, then `mitsake/.venv/Scripts/python.exe mitsake/scripts/m716_analyze.py`. Both one-shot artifacts already exist; do not rerun or overwrite them.

## Interpretation and next step

The interaction representation moved the regret point estimate in the intended direction and added negligible inference cost, but this 20-root interval remains too wide to establish a gain. Do not retune the interactions or alpha on these roots, and do not present the local result as competitive strength. Evaluation-family streak is 1 after M715 Data. The next hypothesis is chosen by the fresh three-family slate in `M-716_post_disposition_three_family_slate.md`; all M716 source seeds 7160201-7160500 are retired, with 7160201-7160223 used to form the cohort and the remainder unused.
