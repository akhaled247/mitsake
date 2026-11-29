# M765 preregistration: per-root workload diagnosis

**Status:** preregistered before native instrumentation changes. Mechanism diagnostic only.

## Question and hypothesis

M764's repeated late-state blocks used equal counts (96 full evaluations per decision), yet paired allocation consumed 11.7% more pooled process CPU and 10.2% more wall time. The cost varied by state and missed the strict 60% CPU consistency gate. M765 tests whether candidate roots have materially different evaluation costs and whether sequential halving assigns more visits to costlier surviving roots.

Hypothesis: on late-game boards, per-root rollout cost is heterogeneous; paired halving's visit allocation correlates positively with high-cost roots, increasing total worker workload versus uniform allocation. If per-root cost is nearly uniform or the paired visit schedule does not increase summed work, this mechanism is falsified.

## Frozen experiment

Add opt-in native diagnostics that accumulate high-resolution elapsed nanoseconds for each completed full depth-2 evaluation, keyed to the registered root ID; preserve existing worker, root-visit, full/fallback, and cap counters. Instrument both arms identically. Validate the added diagnostic is zero/absent when disabled and does not alter chosen moves or visit schedules in deterministic fixtures.

Use 24 deterministic NWL23 legal-policy trajectories with seeds 950000?950023 and snapshot ply 20 as in M762?M764. Run uniform and paired once per identical state, alternating arm order. Both use 16 workers, the first 12 ranked roots, exactly 96 full evaluations, the same staged/ uniform visit schedules, and the existing 6000 ms cap. Do not replace missing states or invalid cells; require at least 16 valid pairs.

Primary measures: per-root mean task elapsed nanoseconds; total summed worker-task nanoseconds; root visit counts; and correlation between per-root cost and paired-minus-uniform visits. Secondary: block process CPU and decision wall, root cost coefficient of variation, and arm-order effects. Report raw per-root observations and state-level summaries. These are descriptive mechanism measures, not CPU-cycle accounting or strength evidence.

## Integrity and falsification

Require exact matching ordered roots, 96 completed evaluations per active decision, zero fallback/cap, correct visit schedules, all 16 workers, legal moves, and source freeze. Exclude no state based on measured cost. The mechanism gains support only if root evaluation costs vary within states and paired allocation increases estimated total task work in the same states; otherwise do not implement cost-aware allocation on this rationale.

No production default, promotion, or competitive claim follows. If supported, separately preregister a cost-aware allocation candidate with a fixed elapsed-time budget and move-quality guardrails before implementation.

## Reproduction

Record implementation and native hashes in `M-765_source_freeze.json`. Run the frozen collector/diagnostic and preserve per-root records under `M-765_measurements.json` plus raw cell artifacts.

## External research transfer

Li and Chi Cheung, ?Best Arm Identification with Resource Constraints,? AISTATS 2024 / PMLR 238, 253?261, study best-arm identification when pulling different arms consumes heterogeneous, potentially stochastic resources. Their Successive Halving with Resource Rationing (SH-RR) allocates resource quotas by elimination phase, samples surviving arms round-robin until a phase quota is consumed, then eliminates half by empirical reward. They analyze deterministic and stochastic resource consumption separately and evaluate on synthetic instances (including K=256) and classification datasets; this is not a Scrabble evaluation. The model assumes bounded resource consumption and a unique best arm; mitsake rollout rewards and resource costs may be correlated, and parallel wall time is not additive task cost.

Transfer: measure cost jointly with rollout reward, and preserve reward-maximization under a hard total compute budget. Do not rank moves by reward-per-cost: the paper's objective is best expected reward under a resource constraint, not highest reward/cost. M765 is the smallest appropriate first step: test whether per-root cost heterogeneity and elimination survivors explain workload before implementing resource-rationed halving. Source: https://proceedings.mlr.press/v238/li24c.html (paper/version); implementation link https://github.com/lzt68/BAI-Resource-Constraint-AISTATS2024-Camera-Ready, main branch as checked 2026-11-20. The linked experiment repository declares MIT licensing; no code is copied into mitsake.
