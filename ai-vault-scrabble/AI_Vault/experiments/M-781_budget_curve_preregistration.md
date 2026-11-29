# M781 preregistration: M752 rollout budget curve

**Status:** preregistered before implementation, source freeze, or seed invocation. **Purpose:** development selection only; no promotion or champion authorization.

## Question and rationale

M776 found the fixed M752 package lost on average against pinned Macondo while using about 1.2% of its CPU. M780 did not support a change from spread to empirical W/D/L ranking, and that change cost slightly more CPU without a supported strength gain. The next mission-directed question is whether the existing M752 policy has a useful strength-versus-thinking-time frontier when given more depth-2 trials.

M756 compared 8 and 32 trials on only two clusters, where both arms lost all games and the result was highly uncertain; 32 trials cost 3.9x CPU and encountered cap/fallbacks. This study adds the missing 16-trial point and uses eight fresh clusters to map the development curve. It does not treat the earlier small result as proof that 32 trials help or hurt. All arms retain the same algorithm; this is a budget-frontier study, not a new algorithm claim.

## Hypotheses

- **H1 (budget response):** at least one higher budget (16 or 32 uniform trials per candidate) improves paired spread over 8 trials under the frozen M752 configuration.
- **H2 (usable frontier):** at least one budget both clears the preregistered development strength gates and retains a supported game-total Mitsake decision-wall advantage over Macondo.
- **Cost prediction:** CPU and search wall rise with budget; cap hits/fallbacks may make scaling nonlinear. A budget is not assumed useful merely because it spends more compute.

The study falsifies H2 if no higher budget meets all selection gates. H1 is rejected for a candidate if its paired 95% upper endpoint is at or below zero; otherwise failure to meet the advancement gate is inconclusive. The eight-cluster development sample is not a final superiority claim.

## Frozen arms

All arms use NWL23 and pinned Macondo v0.13.9 `SIMMING_BOT`. Only the number of Mitsake depth-2 trials changes:

| Arm | Trials per candidate | Other settings |
|---|---:|---|
| `budget8` | 8 | Frozen M752 profile |
| `budget16` | 16 | Frozen M752 profile |
| `budget32` | 32 | Frozen M752 profile |

Frozen shared settings: 12 candidates; rollout depth 2; 6000 ms depth-2 cap; `equity_score_union`; spread objective; legacy-fixed parallel root policy; uniform rack sampling and uniform depth-2 allocation; 16 Mitsake workers; exact-endgame threshold 6; 16 Macondo simulation threads; pinned Macondo binary/helper/configuration and NWL23 assets; same machine and panel harness. No inference, allocator, candidate-pool, evaluator, or timeout changes. Champion and production defaults remain unchanged.

Every cluster runs each arm once as a two-game seat-swapped pair with preserved Mitsake/opponent rack and starting bag. The same official seed is paired across all three arms; later tile draws can diverge after different actions. Run all six possible arm-order permutations once, then repeat the first two in the frozen order shown in `m781_run_cluster.py`; persist the exact order. No outcome-dependent ordering or reruns.

## Cohort and resource controls

Eight fresh official paired clusters: seeds **20297420-20297427**. This is development data only; no confirmatory seed may overlap this block or earlier exposed/retired blocks. Each cluster has six games total. First integrity failure stops collection; that cluster and all uninvoked reservations are retired with no retry or replacement. Require at least seven of the eight clusters for planned selection analysis; a first-failure stop with fewer than seven valid clusters is infeasible and yields no strength selection. Total wall limit 8 hours, maximum 900 seconds per budget arm and 2710 seconds per cluster; retain the M780 generous panel watchdog and graceful legal fallback behavior. A watchdog hit, CPU telemetry failure, incomplete game, illegal move, source drift, or pairing mismatch invalidates the cluster under the first-failure rule.

Before seed invocation: freeze sources/assets/binaries and reservation; run compile/import/`--help`, seedless exact-argv/runtime/native-loader preflight (zero game calls), verify arm configurations and process telemetry, verify legal fallback, then launch the frozen collector. Persist startup stdout/stderr, argv, cwd, environment digest, direct helper-process CPU, whole Mitsake process-tree CPU, per-decision wall, full-game wall, and panel/turn traces. Preserve the successful M780 direct telemetry method and require helper-call coverage to match traced Macondo turns. The watchdog is an operational ceiling, not the time objective.

## Metrics and frozen development selection rule

Primary comparison for each higher budget is the paired per-cluster two-game mean spread difference versus `budget8`; use the two-sided 95% Student-t interval over eight clusters. Also report absolute treatment spread and its two-sided 95% cluster t interval, W/D/L, raw per-game full decision wall and its geometric ratio to Macondo, one-sided 95% t upper bound on the cluster log ratio, whole-tree CPU, Macondo helper CPU, game wall, decision percentiles, cap/fallback counts, completed rollout work, and legal fallback counts. Do not infer compute equality from worker counts.

A higher budget is eligible for a frozen independent confirmation only if all are true on these development data:

1. paired mean spread improvement over budget8 is at least **+8 points/game**, with paired two-sided t95 lower endpoint **above 0**;
2. absolute mean spread is at least **+10 points/game**, with two-sided t95 lower endpoint **above 0**;
3. total per-game Mitsake full-decision-wall / Macondo SIMMING wall geometric ratio has a one-sided 95% cluster log-ratio upper bound **below 1**;
4. at least seven of eight paired clusters are valid, with no unresolved integrity/resource anomaly.

If more than one qualifies, select the lowest-trial qualifying budget. If none qualifies, select no candidate and return to the gap matrix for the next justified integration. These are development selection criteria only; independent confirmation and the existing champion promotion court remain mandatory. Do not loosen criteria after results. CPU is reported as a separate resource diagnostic and is not substituted for the mission's per-game thinking-time endpoint.

## Integrity, multiplicity, and interpretation

The two planned contrasts are 16-vs-8 and 32-vs-8; report both without optional stopping. This is a development screen, not a confirmatory familywise claim. No repeated peeking, dropping an arm after seeing outcomes, training on the outcomes beyond the frozen selection rule, or post-hoc threshold changes. Paired seed assignment holds initial state/racks constant where the harness permits; same seeds do not imply identical later draws after strategies diverge. Report all arms and uncertainty, including cost and failures. A positive mean without the frozen gates is not a supported improvement.

The process is invalid if the config does not match the table, source hashes drift, panel identity/seed/seat swap/rack preservation fails, direct helper telemetry does not cover every Macondo call, CPU coverage is missing, any game is truncated/illegal, startup provenance is missing, or a reserved seed is reused. No outcome aggregate may be computed until collection ends or stops under the frozen rule. Aggregate once.

## Reproduction and artifacts

From repository root, use the frozen `m781_run_all.py --execute` collector, followed once by `m781_aggregate.py` if and only if the registered integrity and sample rules permit. Exact source freeze, seed reservation, startup logs, progress, panels, traces, aggregate, and disposition belong under `ai-vault-scrabble/AI_Vault/experiments/M-781_*`. Do not run M780 aggregation again. No production defaults, champion registry, or promotion state may change from this development study.
