# M780 preregistration: empirical W/D/L transfer with collector preflight

**Status:** preregistered before runner implementation, freeze, preflight, or seed invocation. **Primary family:** evaluation and decision utility. **Secondary:** collector startup integrity.

## Basis

M778 passed implementation feasibility for empirical W/D/L ranking on parallel legacy-fixed roots. M777 stopped because its treatment was not yet implemented. M779 stopped before any panel: its collector routed seed 20297364 to the M777 runner, whose frozen range ended at 20297363, causing argparse exit code 2. No comparative game data were produced. M623's serial signal (+37.45 paired mean; 95% CI [-12.61,+87.51]) and M776's M752 deficit remain rationale only.

M780 repeats the same one-variable scientific question on fresh seeds only after a stronger seedless command preflight. It does not pool or reuse M777/M779 data or seeds.

## Amendment 01 — M779 runner-route diagnosis

Before M780 freeze or seed invocation, source audit found M779's copied collector still invoked `m777_run_cluster.py`. M780's command preflight must verify `runner_path == mitsake/scripts/m780_run_cluster.py` and must return `seed_consumed=false` and `game_invocations=0`. No M780 arms, seeds, endpoints, or thresholds changed.

## Hypothesis and arms

**H1:** Under the fixed M752 12-candidate, 8-trial parallel package, empirical W/D/L ranking of completed raw rollout returns improves paired spread against Macondo relative to mean-spread ranking while preserving total decision-wall advantage.

Use seeds 20297392-20297419: 28 paired NWL23 clusters, two seat-swapped games per arm per cluster, preserving Mitsake's rack (112 games total).

- Control: M752 `depth2_objective=spread`.
- Treatment: same package with only `depth2_objective=empirical_win_prob`.
- Both: Rust depth 2; 12 candidates; 8 trials; 6,000ms cap; `equity_score_union`; legacy-fixed parallel root policy; uniform independent trials; 16 Mitsake workers; exact unseen threshold 6; pinned Macondo v0.13.9 SIMMING_BOT, 16 threads, fixed master seed.
- Treatment uses only completed raw rollouts and the existing W/D/L rate/spread tie-break. No CV, parallel board-bingo strata, or alternate root policy.

## Preflight and collection controls

Freeze all code/assets/binaries/reservation before preflight. The cluster runner exposes `--preflight --seed 20297392` to validate the exact argument vector, seed membership, runner/assets, and loaded native module without making a game call or creating game data. Save stdout/stderr and a command/environment digest. The collection runner must require a passing preflight before dispatching any cluster.

For every cluster, persist captured child stdout/stderr even if the child exits before creating its seed folder or process record. Record exact argv and cwd, plus hashes of stdout/stderr and the frozen native extension. Do not stream panel outcomes in the progress file. Alternate arm order by seed parity. Stop on first integrity failure and retire remaining seeds. No retry/replacement. Eight-hour total bound; 890 seconds per arm, 1,810 seconds per cluster; require 1,810 seconds remaining before each cluster. Aggregate once only with at least 24 valid clusters.

## Frozen endpoints and gates

Primary: treatment-minus-control mean spread per paired cluster. Use the unchanged M623 two-sided paired t 95% gate: mean >= +8 and lower endpoint > 0; upper < 0 rejects; otherwise inconclusive.

Also report treatment absolute spread (two-sided 95% cluster interval), preserving M770 strength bar mean >= +10 and lower > 0. Compute treatment/Macondo total decision-wall ratios with one-sided 95% t upper bounds on log ratios, both raw and M776-Amendment-01 telemetry adjusted; both upper bounds must be < 0. Report CPU, W/D/L, phase costs, caps/fallbacks, and move disagreement as secondary diagnostics. Joint strength/time claim requires the absolute strength and both wall gates. Passing only the paired gate authorizes independent confirmation, not adoption/promotion.

## Stop and integrity rules

Any failed preflight ends M780 before seed invocation; correct the runner and issue a preregistration amendment/new freeze before execution. Any invalid cluster triggers the first-failure stop and retires all uninvoked reserved seeds. Require correct objective/package, legal complete panels, paired initial state, direct Macondo helper coverage, whole-tree Mitsake CPU, no watchdog/fallback protocol failures, and unchanged frozen sources. No outcomes from M777/M779 are analyzed or pooled. No defaults/champion changes.

## Reproduction

After freeze and seedless preflight, run the frozen `m780_run_all.py --execute`; the collector performs and archives its own preflight before any seed. Run `m780_aggregate.py` exactly once only after completion/registered stop and at least 24 valid paired clusters. Archive all inputs, logs and data under `AI_Vault/experiments/M-780_*`.
