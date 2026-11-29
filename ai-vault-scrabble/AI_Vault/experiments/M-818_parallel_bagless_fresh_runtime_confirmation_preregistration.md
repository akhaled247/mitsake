# M818 preregistration: fresh-position runtime confirmation for parallel bagless search

**Primary family:** Search structure and endgame solving. **Secondary:** Runtime/performance. **Status:** register before any M818 position capture or timing. This is a new-cohort performance confirmation of M817 only; no playing-strength claim or production promotion.

## Evidence and hypothesis

M817 passed fixed-depth serial/parallel move and value parity at depths 1-4. On eight M816 development fixtures, four-worker PVS had 0.846 median wall ratio (missed the preregistered <=0.75 gate), 0.547 geometric process-CPU ratio (passed <=1.35), and maximum wall ratio 1.9998. The result is heterogeneous and does not establish runtime generalization.

**Hypothesis:** on a new cohort of legal, reachable bag-empty 7-10-total-rack-tile positions, the unchanged four-worker PVS route will reduce median decision wall by at least 25% versus the serial route, while keeping geometric process-CPU ratio <=1.35. This tests generalization of M817's exact implementation and gates; it does not test a new algorithm or estimate competitive strength.

## Frozen cohort, arms, and evaluation

- Generate exactly eight eligible states from a one-shot local Greedy self-play scan of seeds 8180101-8180120. Capture when the bag is empty and the combined racks contain 7-10 tiles. Stop capture at eight states or 300 seconds. Retain attempted seeds and eligibility counts. No Macondo game/helper, official seed, cloud runtime, or external transfer.
- Arms: unchanged `SearchAgent` bagless route, candidate count 12, 16 nominal trials, exact threshold 6, rollout depth 2, `equity_score_union`, 6,000ms route cap; control `bagless_horizon_workers=1`, treatment `=4`. Same state and agent seed per pair. Alternate arm order by position index.
- Run each arm exactly once per captured position. Record action, legality/tile invariant, full decision wall, process CPU, completed depth, nodes, fallback, and candidate counts. Freeze source/runtime/lexicon/positions hashes before timing.
- Correctness prerequisite: rerun the focused Rust fixed-depth serial/parallel action/value and interruption fixture and focused Python route/default tests. A correctness failure stops timing and retires the cohort without action-agreement analysis.
- Primary performance metrics: median paired treatment/control decision-wall ratio and geometric mean process-CPU ratio. Apply M817's unchanged descriptive gates: wall <=0.75 and CPU <=1.35. Report every pair, maximum wall/CPU ratios, completed depths, fallback and integrity. No p-value or strength inference for n=8.
- A full 8-state capture is required. Capture shortfall is a feasibility failure; do not widen the seed range or change the tile band after observing it. Any arm exception, illegal action, tile-invariant failure, or missing result invalidates the one-shot cohort; no replacement.

## Decision and promotion boundary

If both performance gates pass with all eight valid pairs, M817's wall-efficiency effect is independently supported only for this bagless position stratum; next preregister a fresh competitive decision-value screen before any full-game panel. If either gate fails, close four-worker PVS as a runtime no-go for this configuration and move to a different integration gap. Neither outcome changes production defaults or champion. The result cannot be used as evidence of strength superiority or game-total time savings.

## Resources and reproduction

Local Windows only; at most 20 seedless self-play captures / 300 seconds, then 16 decisions x 6 seconds plus correctness checks. No Macondo helper, CGP, official seed reservation, cloud, or lexicon transfer. M816 is not reused. Write once to `AI_Vault/external_runs/M818/`; do not repeat a favorable result on this cohort.

From `mitsake/`, use the frozen runner `scripts/m818_parallel_bagless_fresh_runtime_confirmation.py --preflight`, then the same command without `--preflight`. Artifacts include cohort seed provenance, pre-timing source freeze, progress rows, result JSON, and final hash manifest.
