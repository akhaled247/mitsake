# M649 phase-conditioned stochastic reply screen results

**Date:** 2026-11-15. **Primary family:** Opponent action/reply policy (first experiment in this family after Compute-allocation streak 2). **Status:** integrity passed; registered screen gate failed; result is inconclusive. **No confirmation, rung, default, or champion change.**

## Integrity and frozen conditions

Both arms completed the 10 scheduled games across seeds 20271223-20271227, with two rack-preserving seat-swapped games per seed. The 18-file source/runtime/opponent/data freeze verified before collection and again before analysis. All games were terminal and untruncated; opponent version, seat assignments, seed coverage, EX-182-derived settings, logs, and source hashes passed. Combined panel wall time was 996.17 seconds, below the 3,600-second cap.

The control used max-score replies; treatment used the existing streamed phase-conditioned equity softmax, with temperature 6 when the projected public bag after the root move was >=10 and 4 otherwise. Both arms used the same `equity_score_union` candidates, depth 2, 12 candidates, 8 trials, legacy utility/transition, uniform rack/allocation, and 1,200ms per-decision search cap. The M649 policy did not use gamma=1.25; that coefficient belongs to a separate action-likelihood/rack-posterior path.

## Registered outcome

For each seed, average the two seat-swapped treatment-minus-control spreads, then form a paired t interval over five seed clusters (df=4).

| Seed | Treatment minus control, seed-average points |
|---:|---:|
| 20271223 | -145.5 |
| 20271224 | -183.5 |
| 20271225 | +78.5 |
| 20271226 | -33.5 |
| 20271227 | +19.5 |

The paired mean was **-52.9 points**, with a two-sided 95% t interval **[-189.6, +83.8]**. The preregistered screen gate (mean >=+8 and lower endpoint >0) did not pass. The evidence-against condition (upper endpoint <=0) also did not pass. Therefore the result is **inconclusive**: the point estimate is unfavorable, but five seed clusters leave substantial uncertainty. The preregistered independent confirmation is not authorized. No general-strength or official EX-182 rung claim follows.

Absolute panel means were +30.6 (control; 95% CI [-52.7,+113.9]) and -22.3 (treatment; 95% CI [-92.1,+47.5]). These are descriptive screens only.

## Preregistered compute diagnostics

| Measure | Control | Treatment |
|---|---:|---:|
| Panel wall seconds | 461.77 | 534.40 |
| Search decisions | 115 | 125 |
| Completed depth-2 trials | 14,120 | 14,999 |
| Depth-1 fallbacks | 1,616 (10.27%) | 2,169 (12.63%) |
| Decision overruns | 0 | 0 |
| Per-decision wall median / p95 / max (ms) | 918 / 1,615 / 2,365 | 916 / 1,832 / 2,087 |

These work-count and timing summaries are descriptive. The 1,200ms cap was equal, but treatment completed a different number of trials and turns; this experiment is equal-clock, not equal-work. No threshold or policy was tuned from these observations.

## Disposition and continuation

Retire seeds 20271223-20271227; do not retry, replace, pool, or refit on them. The next fresh Macondo seed is 20271228. M649's slate had incorrectly attached gamma=1.25 to the reply sampler; source audit corrected the record before preregistration and collection. No M649 evidence supports deploying the softmax reply policy. The Opponent action/reply policy family streak is 1; select the next substantive hypothesis from a fresh multi-family slate.

## Artifacts and reproduction

- Preregistration: `M-649_phase_reply_policy_screen_preregistration.md`.
- Freeze and exact control/treatment commands: `M-649_implementation_freeze.json` (18 frozen inputs).
- Integrity-gated primary analysis: `M-649_screen_analysis.json`.
- Preregistered resource summaries: `M-649_resource_diagnostics.json`.
- Raw panels, logs, and per-turn traces: `M-649_control_panel.*` and `M-649_treatment_panel.*`.
- Reproduce the input check with `mitsake/.venv/Scripts/python.exe mitsake/scripts/m649_verify_freeze.py`; reproduce the integrity-gated endpoint with `mitsake/.venv/Scripts/python.exe mitsake/scripts/m649_analyze_screen.py`; reproduce the resource summary with `mitsake/.venv/Scripts/python.exe mitsake/scripts/m649_resource_diagnostics.py`.
