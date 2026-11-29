# M777 preregistration: win-probability utility on the M752 parallel package

**Status:** preregistered before M777 implementation freeze and before reserved seeds are invoked.  
**Primary family:** evaluation and decision utility.  
**Secondary family:** runtime and measurement.

## Question and evidence

M776 evaluated the unchanged M752 16-worker spread package on 32 fresh clusters. It lost by a mean 23.80 points/game (95% CI [-49.59,+1.99]) while using 3.4% of Macondo's decision wall and 1.2% of its process CPU. Its search had zero 6-second cap hits. This demonstrates substantial unused time headroom and a strength problem at the measured budget; it does not show that equal worker counts were compute matched.

M623 previously compared spread with Mitsake's existing `empirical_win_prob` objective on 20 fresh paired clusters at the 1,200ms EX-182 court. The paired mean favored win probability by 37.45 points, but its 95% CI [-12.61,+87.51] was inconclusive. M777 tests whether that signal transfers to the current M752 parallel package and the rung-13 Macondo configuration used by M776. M623 and M776 seeds/outcomes are not part of M777's analysis.

Pinned Macondo v0.13.9 source uses `AutoStopper` in `montecarlo/stopping_condition.go`: it ranks simulated plays by empirical win percentage, prunes with time-uniform confidence bounds, and uses equity as a tie-break when the game is near certainly won or lost. The `SIMMING_BOT` request uses simulation and endgame but does not activate `HasInfer`; M777 therefore tests the win-probability utility only, not Macondo's full Stop99 stopping rule or inference. Source pin: `8a2a24b89445e52162b37ff850e2c1f944fca797`. Macondo is GPL-3.0; M777 reuses no Macondo code. Mitsake's existing opt-in `empirical_win_prob` implementation is used unchanged.

## Hypothesis and arms

**H1:** Ranking the same independent depth-2 rollout returns by empirical W/D/L value rather than mean spread will improve Mitsake's paired spread against Macondo under the M752 16-worker package, without erasing its game-total thinking-time advantage.

Each fresh seed cluster runs four NWL23 games: two seat-swapped games for each arm, preserving the Mitsake rack across the seat swap.

- **Control:** M752 16-worker package with `depth2_objective=spread`.
- **Treatment:** identical package with only `depth2_objective=empirical_win_prob`.
- Both arms: pinned Macondo v0.13.9 SIMMING_BOT, Rust depth 2, 12 candidates, 8 trials, 6,000ms decision cap, `equity_score_union`, parallel rollouts, 16 Mitsake workers, 16 Macondo SIMMING threads, same lexicon/rules, fixed Macondo master seed, and direct helper-process telemetry.

The source implementation confirms empirical W/D/L is compatible with parallel rollouts and uniform independent trial allocation. No other search option, threshold, objective formula, or opponent setting may vary.

## Seeds and resource limits

Reserve 28 fresh cluster seeds, 20297336-20297363. This is 112 scheduled games. M776's 20297304-20297335 remain consumed and unavailable; M623's 20270553-20270572 remain unavailable. No retries or replacement seeds.

Run clusters serially, alternate arm order deterministically by seed parity, and inspect no scores/spreads/wins until collection ends or the registered integrity/resource stop is reached. Stop on the first invalid cluster and retire every remaining reserved seed. The total wall bound is eight hours; each arm has an 890-second watchdog, each paired cluster has an 1,810-second outer watchdog, and do not start a new cluster unless 1,810 seconds remain. Summarize outcomes only with at least 24 integrity-valid complete clusters. All CPU/process tracing and full-game records are retained by arm.

## Endpoints and frozen gates

Primary integration endpoint: per-cluster treatment-minus-control mean spread over each arm's two seat-swapped games. Use the M623 two-sided paired Student-t 95% interval. The objective-transfer gate is unchanged: mean difference at least +8 points/game and lower endpoint above zero. Upper endpoint below zero rejects the objective on this court; all other results are inconclusive.

Also report, separately for each arm:

1. Absolute mean spread versus Macondo with a two-sided 95% cluster t interval. Preserve the existing M770 strength bar: mean at least +10 and lower endpoint above zero.
2. Total Mitsake/Macondo decision-wall ratio per cluster, with the one-sided 95% upper t bound on log ratios. Report raw and conservative telemetry-adjusted denominators using M776 Amendment 01's fixed residual subtraction. The efficiency condition is an upper endpoint below zero.
3. Process CPU ratios, CPU and wall by game phase, cap/fallback counts, selected moves, and legality/protocol results.

The treatment demonstrates the owner mission's strength/time objective only if its absolute strength and both raw and adjusted game-total time conditions pass. Passing the paired integration gate alone authorizes only a fresh independent confirmation candidate; it is not promotion or an adoption decision. No formal promotion criterion is changed.

## Integrity and analysis controls

Every panel must have two complete seat-swapped games, NWL23 rules, rack preservation, legal terminal games, and exact arm settings. Direct Macondo process rows must map one-to-one to Macondo turn rows with unique PID/create-time identities, valid lifecycle/CPU fields, zero exit code, and no timeout/cap termination. Mitsake and direct Macondo process CPU must be measured from retained process handles. The runner's progress channel may expose only seed, arm order, elapsed time, call/row counts, and integrity booleans.

Freeze all source/config/binary hashes and validate the reservation before invoking seed 20297336. The aggregator runs once, only after collection completes or an allowed resource stop. Same seed does not imply matched downstream draws after the arms diverge; describe the pairing as initial-state/seed-cluster pairing, not common-random-number trajectories.

## Reproduction

After source freeze, reproduce with `mitsake/.venv/Scripts/python.exe mitsake/scripts/m777_run_all.py --execute`, then run the frozen `m777_aggregate.py` exactly once when the sample gate allows it. Record all runner, aggregate, source-freeze, and data artifacts under `AI_Vault/experiments/M-777_*`. No production defaults, champion, or promotion state change in M777.

## Amendment 01 — bounded cluster watchdog

Before any reserved seed was invoked, the runner implementation clarified the resource bound as 890 seconds per arm and 1,810 seconds per two-arm cluster. This makes the preregistered “do not start unless 1,810 seconds remain” operationally enforceable while preserving the eight-hour total wall bound. No hypothesis, arm, endpoint, threshold, sample minimum, or seed changed. This amendment is part of the frozen preregistration.
