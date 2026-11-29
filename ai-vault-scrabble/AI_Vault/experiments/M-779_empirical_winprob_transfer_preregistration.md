# M779 preregistration: empirical W/D/L utility on the parallel M752 package

**Status:** preregistered after M778 feasibility verification and amended before any M779 seed invocation. **Primary family:** evaluation and decision utility. **Secondary:** runtime measurement.

## Basis and hypothesis

M776 found M752's strength gate failed (mean -23.80 points/game; 95% CI [-49.59,+1.99]) while M752 used 1.22% of Macondo's geometric process CPU. This establishes a strategic gap and compute headroom, not a compute-matched comparison. M623's serial empirical W/D/L objective favored spread by +37.45 paired points/game, but its interval [-12.61,+87.51] was inconclusive. M777 did not test outcomes: it stopped because the parallel path lacked per-root return samples and rejected the treatment.

M778 implemented a narrowly scoped parallel path and passed fixed-position integration/correctness checks. The candidate uses the existing empirical W/D/L rule on complete raw rollout returns; no utility formula, candidate support, sampling policy, allocation, or threshold changes.

**H1:** Under M752's fixed 12-candidate, 8-trial parallel package, empirical W/D/L ranking will improve paired spread against Macondo relative to mean-spread ranking, while preserving total decision-wall advantage.

## Arms and evaluation court

Use 28 fresh paired NWL23 seed clusters, 20297364-20297391. Each cluster has two seat-swapped games per arm, with Mitsake rack preservation (112 games total).

- Control: M752 package, `depth2_objective=spread`.
- Treatment: identical M752 package, `depth2_objective=empirical_win_prob`.
- Both: Rust depth 2, 12 candidates, 8 trials, 6,000ms rollout cap, `equity_score_union`, legacy-fixed parallel root policy, uniform independent trial allocation, parallel rollouts, 16 Mitsake workers, exact-endgame unseen threshold 6, and pinned Macondo v0.13.9 SIMMING_BOT with 16 threads and fixed master seed.
- Treatment-only constraint: completed raw rollout returns feed the existing W/D/L rate and spread tie-break; capped/incomplete trials are excluded. No rack-point CV, board-bingo stratification, or other parallel root policy.

## Collection controls and budgets

Alternate arm order deterministically by seed parity. Capture direct Macondo process CPU/wall telemetry and whole-tree Mitsake process CPU. Preserve panels, turn traces, helper traces, and stdout/stderr by arm. The progress channel exposes integrity/resource metadata only. Do not inspect outcomes until all collection ends or the registered stop occurs.

Stop at the first invalid cluster and retire all remaining seeds. Total wall bound: eight hours. Each arm watchdog: 890 seconds; paired-cluster watchdog: 1,810 seconds; do not start a cluster unless at least 1,810 seconds remain. No retries or replacement seeds. Aggregate once only after collection completion/registered stop and at least 24 integrity-valid paired clusters.

## Endpoints and frozen gates

Primary relative endpoint is each cluster's treatment-minus-control mean spread over its two games. Use the unchanged M623 two-sided paired Student-t 95% gate: mean >= +8 points/game and lower endpoint > 0. Upper endpoint < 0 rejects; all other results are inconclusive.

Also report each arm's absolute mean spread and two-sided 95% cluster t interval. Preserve the M770 strength bar: treatment mean >= +10 and lower endpoint > 0. Report treatment/Macondo total decision-wall ratios using one-sided 95% t bounds on log ratios, raw and M776-Amendment-01 telemetry adjusted; both upper bounds must be < 0. Report CPU, W/D/L, per-phase cost, cap/fallback counts, and selected-move disagreement as secondary diagnostics.

The joint strength/time claim passes only if treatment meets the absolute strength bar and both decision-wall conditions. A paired objective gate pass alone licenses only independent confirmation. M779 is not promotion and does not authorize a default/champion change.

## Falsification, contamination, and integrity

Any invalid panel, objective mismatch, non-legal game, missing Macondo helper trace, inconsistent initial-state fingerprints, frozen-source mismatch, or watchdog/cap failure triggers the registered stop. M776 and M623 are rationale only and contribute no M779 outcomes. M777's entire seed block remains retired. Do not change test distribution, objective formula, seed policy, thresholds, or package after seeing results.

Before the first seed, freeze all M779 code, configuration, the actual native extension loaded by panel child processes, Macondo binaries/data, runtime, preregistration, and reservation. Verify the frozen extension is selected through the runner's inherited `PYTHONPATH`. Run the one-shot aggregator exactly once when the sample gate permits. No production defaults change.

## Source and reproduction

Mitsake compatibility implementation: M778 changes in `agents.py` and `scrabble_native/src/search.rs`. Cross-domain algorithms are not imported into M779; this is a direct validation of the existing utility mechanism. Reproduce with the frozen M779 freeze, serial collector, and one-shot aggregator scripts under `mitsake/scripts/`.

## Amendment 01 — verify the loaded extension module

Before any reserved seed was invoked, a seedless `--help` smoke exposed that the loader asserted the package `__init__.py` path instead of the compiled extension path. No game or seed was run. The loader now resolves `scrabble_native.scrabble_native.__file__` and checks its SHA256 before starting the panel. The initial preseed freeze is retained as `M-779_source_freeze.json`; the corrected final freeze is `M-779_source_freeze_02.json`. No arm, utility, threshold, seed, or evaluation rule changed.
