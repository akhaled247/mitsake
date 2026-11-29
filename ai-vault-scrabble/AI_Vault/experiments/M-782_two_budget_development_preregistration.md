# M782 preregistration: M752 8-vs-16 trial budget screen

**Status:** prospective development-only study. **Primary mechanism family:** compute allocation and simulation budget. **Candidate lineage:** fixed M752 parallel depth-2 package; M781's three-arm study stopped before its analysis minimum because budget32 exceeded its operational watchdog. No M781 game outcomes inform this design. No confirmation or promotion is authorized.

## Question and causal hypothesis

Does doubling uniform depth-2 trials per candidate from 8 to 16 improve general competitive outcomes enough to clear the already established development gates while retaining a per-game decision-wall advantage against pinned Macondo v0.13.9 SIMMING?

Mechanism: more independent reply simulations should reduce root-action ranking noise and improve selection of moves whose expected spread is higher. The effect should appear as a positive paired per-cluster spread difference, with benefits concentrated in decisions where the 8-trial root ranking is uncertain. Against this, the larger budget consumes more time and may hit the 6-second per-rollout cap/fallback path; a gain that fails the total decision-wall gate is not a usable frontier point.

This is a two-point budget screen, not evidence that trial count alone explains the existing strength gap. It is falsified for this candidate if the paired 95% upper endpoint is at or below zero. If the upper endpoint is above zero but the advancement gates fail, the outcome is inconclusive or operationally unusable, not proof of no effect. If neither budget16 nor the baseline clears absolute-strength and total-wall gates, select no package and return to the ranked integration gap matrix.

## Frozen arms and conditions

Use NWL23 throughout. Compare the fixed M752 profile against pinned Macondo v0.13.9 SIMMING_BOT on the same machine:

| Arm | Trials per candidate | Difference from other arm |
|---|---:|---|
| `budget8` | 8 | baseline |
| `budget16` | 16 | trial count only |

Both arms: 12 candidates; rollout depth 2; 6,000ms depth-2 cap; `equity_score_union`; spread objective; legacy-fixed parallel roots; uniform rack sampling and depth-2 allocation; 16 Mitsake workers; exact-endgame threshold 6; Macondo 16 simulation threads; frozen M780/M781 assets, executable, helper, master seed, telemetry and panel configuration. No inference, allocator, candidate-pool, evaluator, timeout, objective, or production-default changes. The source freeze must verify the inherited M780 baseline before any seed invocation.

Each seed cluster runs both arms once, each as a two-game seat-swapped pair with preserved initial agent racks and bag. Rotate arm order evenly (8 then 16 on alternating seeds). Same-seed coupling guarantees only the matched initial state; later draws may differ after divergent play. No reruns, replacements, interim outcome looks, or outcome-dependent ordering.

## Cohort, resource bound, integrity and stopping

Reserve eight fresh official clusters beginning at seed 20297428, after confirming no overlap with any consumed, retired, or reserved seed. These are development seeds only. There are four games per cluster, 32 planned games total. Stop at the first integrity failure; retire that seed and all later uninvoked seeds. No replacement. Require at least seven valid clusters for analysis. If fewer than seven pass, do not aggregate outcomes and return to the integration gap matrix.

Operational limits: 8 hours total collection; 900 seconds per arm; 1,900 seconds per cluster. Any timeout, incomplete/illegal game, wrong panel identity/config, source drift, mismatched initial rack/bag fingerprints, missing direct helper CPU coverage, invalid Mitsake process-tree CPU coverage, or startup/provenance failure invalidates the cluster and stops collection. Watchdogs are operational limits, not the efficiency endpoint. Save stdout/stderr and exact argv/cwd/environment digest for every child. Require direct Macondo helper process records to match all traced Macondo turns. Record whole Mitsake process-tree CPU, Macondo helper CPU, game wall, per-decision wall, cap/fallback counts, and rollout work.

Before running: compile/import and CLI checks, instantiate both search configurations, verify the exact native extension and asset hashes, run a seedless exact-command preflight that reports zero game invocations and no consumed seed, verify the frozen reservation, then launch the one-shot collector. Freeze preregistration, reservation, scripts, and inherited inputs before that preflight. Aggregate at most once, only after normal completion or a registered stop with at least seven valid clusters.

## Outcomes, uncertainty and fixed selection gates

Primary treatment contrast: for each valid seed, the mean of its two budget16 game spreads minus the mean of its two budget8 game spreads. Report the mean and two-sided Student-t 95% interval over seed clusters (df = n-1). Also report absolute per-game budget16 spread and its two-sided cluster t interval, W/D/L, geometric total per-game full-decision-wall/Macondo ratio and its one-sided 95% upper confidence bound on the cluster log ratio, whole-tree CPU, helper CPU, game wall, decision-time percentiles, rollout/cap/fallback counts, and legality/integrity.

Budget16 is eligible for fresh independent confirmation only if all gates pass:

1. Paired mean spread gain over budget8 is at least +8 points/game and its two-sided 95% lower endpoint is above zero.
2. Absolute budget16 mean spread is at least +10 points/game and its two-sided 95% lower endpoint is above zero.
3. The one-sided 95% upper bound on the cluster log ratio of per-game total decision wall (Mitsake / Macondo SIMMING) is below zero.
4. At least 7/8 clusters pass every integrity and resource requirement, with no unresolved anomaly.

If eligible, it may be frozen for a separate fresh-seed confirmation; it is not thereby a champion or promotion candidate. Otherwise select no package and choose the next established-method integration from the existing gap matrix. Report CPU separately; equal worker count is not compute matching. No post-result threshold, metric, cohort, or opponent changes.

## Falsification, contamination and reproduction

The experiment cannot answer whether the budget curve is compute-matched: CPU per decision and per game is explicitly measured, and the target is the mission's full decision wall. It cannot establish strength against all opponents or across CSW/WESPA; its domain is NWL23 Macondo SIMMING. Initial-state pairing does not imply identical trajectories or later tile draws. A timeout, telemetry mismatch, illegal play, or frozen-source mismatch is an integrity/operational failure, not a strength result.

No M781 panel, seed, or outcome will be reused or analyzed as M782 evidence. Reproduction commands, once frozen, will be recorded in the M782 source freeze and checkpoint. Artifacts belong under `ai-vault-scrabble/AI_Vault/experiments/M-782_*`. Champion and production defaults remain unchanged regardless of this development result.
