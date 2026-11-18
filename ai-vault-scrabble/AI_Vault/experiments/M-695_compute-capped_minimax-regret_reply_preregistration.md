# M695 preregistration: compute-capped minimax-regret reply selection

**Status:** preregistered before M695 implementation changes or fresh game seeds. **Date:** 2026-11-16. **Primary family:** Opponent action or reply policy (streak 2 after M694 Search; this family was selected in the recorded M694 three-family slate). **Secondary:** Search structure; compute allocation.

## Hypothesis

At a fixed 6,000 ms maximum Mitsake decision budget, choosing among a common root action set by the frozen M673 minimax-regret rule over `max_score`, `score_top3_uniform`, and `equity_softmax_all` reply models will improve paired game spread against pinned Macondo opponents relative to the same root-search configuration using `max_score` alone.

The M673 decision rule and three models are unchanged. Its selection-world count is reduced to fit a live decision: treatment evaluates all 12 root actions under each of the three models on common hidden-rack worlds, in complete round-robin batches, and applies minimax regret to the model-by-action means. A batch contains one model-world evaluation for each of 12 actions and each of 3 models. Incomplete batches are discarded uniformly. If no batch completes before the deadline, treatment returns the frozen legal static-equity fallback. This is a compute-capped online adaptation; it does not reuse M673's 32 worlds/model selection precision or claim an exact replication of M673's local estimator.

## Baseline, treatment, and compute court

- Baseline: the current Rust `SearchAgent` with at most 12 root candidates (`candidate_pool=equity`, ordered by the existing static-equity ranking), depth-2 legacy transition/spread utility, `max_score` reply, uniform rack model/allocation, and a 6,000 ms per-decision rollout cap.
- Treatment: same engine build, lexicon, root candidate support/order, endgame handling, legal-move generation, clock, seat, game, and 6,000 ms per-decision cap. Replace only final root-action selection with the M673 minimax-regret rule over the three frozen reply models. Root support is the same ordered at-most-12 static-equity actions as baseline.
- One worker/process per Mitsake agent. Record wall and process CPU time, completed model-world calls and complete batches, batch tail, deadline overrun, and fallback use per turn. Stop starting a batch once its estimated completion cannot fit; retain only complete batches. Maximum observed overrun is 250 ms; any greater overrun, illegal move, model-support mismatch, or non-finite utility fails the panel integrity gate.
- The court is exploration evidence at 6,000 ms, not EX-182 promotion evidence. No defaults, champion, rung, or EX-182 change.

## Amendment 02 — identical bounded root support (before fresh local retry)

The first amended local pilot was stopped after its first treatment row showed 135 model-world calls in three reported batches. Since each batch must contain three models, that row implies 15 actions, while the registered root support is at most 12. The cause is the `equity_score_union` pool: it can return more than its nominal candidate count. The affected local frame 6951011-6951014 is retired; preserve its partial JSONL as a protocol-failure artifact and do not rerun or inspect it for move-quality outcomes.

For both arms, set `candidate_pool=equity`, which yields the same static-equity-ranked support of at most 12 in Python and Rust. The online adapter must reject support larger than 12, and Tier 1 verifies support cardinality and ordering. This is a preregistered integration repair; all reply models, utility, selector, budgets, metrics, panel design, and strength thresholds remain unchanged. The corrected runtime pilot uses fresh local seeds 6951021-6951024, after a new source freeze; no Macondo seeds are reserved.

## Amendment 03 — bounded local trajectory generation (before final local runtime retry)

The corrected 6951011-6951014 pilot completed on 17 eligible roots: all moves were legal, treatment completed at least one full batch on all 17/17 decisions, maximum and p99 treatment decision overrun were 0 ms, and support was bounded to 12. The total pilot took 601.56 seconds, exceeding its 600-second execution cap by 1.56 seconds. Do not classify the cap as passed, and do not use these roots again.

The run spent most wall time advancing the four RandomAgent trajectories through Python full move generation; that is pilot-fixture construction cost rather than selector runtime. For one final local feasibility retry, replace only the local trajectory generator with reachable NWL23 games advanced by the existing Rust `generate_plays_best` move generator. Keep four seeds, the same five sampled plies, exact-endgame exclusion, both search arms, all decision and integrity gates, and the 600-second total cap. This is a bounded runtime-fixture repair, not an opponent-policy or strength change. Use fresh local seeds 6951031-6951034 after a new freeze. If the cap is exceeded again, stop M695 before reserving any Macondo panel seeds.

## Amendment 04 — exclude positions without legal root plays (before final local retry)

The 6951031-6951034 local retry was interrupted after its first treatment row had no M695 policy counters, despite being counted as an eligible root. The adapter is correctly bypassed when legal play generation returns no play and the engine falls back to exchange/pass. This state is outside the registered 12-action selector mechanism. Retire all four seeds and preserve the partial JSONL as an eligibility-protocol failure; do not reuse roots or inspect move-quality outcomes.

Before counting a runtime-pilot root as eligible, require that the existing native `generate_plays_best` returns a legal play and that the public exact-endgame eligibility check is false. Otherwise count and report the root as excluded, then advance the trajectory normally. Both arms, root support, timing gates, and 600-second cap stay frozen. A final fresh local run uses seeds 6951041-6951044 after a new source freeze. Any further runner/protocol failure ends M695 without Macondo seed reservation.

## Amendment 05 — seed-frame correction (before another local invocation)

The 6951041-6951044 invocation was stopped immediately after its first two rows showed that the pilot constant still named the retired 6951031-6951034 frame. No results from this invocation are valid; preserve its partial JSONL and retire all seeds 6951041-6951044. The preregistered final local retry now uses fresh seeds **6951051-6951054**. The freeze utility must embed and verify the seed range imported from the pilot source so this mismatch cannot recur. All other criteria remain fixed. If any further preregistration, source, seed, or runtime gate fails, dispose M695 and do not reserve Macondo panel seeds.

## Correctness and feasibility gates before any panel seeds

1. Focused Tier 1 tests verify deterministic minimax-regret action choice, identical ordered root support (up to the 12 candidates available in a state), common rack worlds across models/actions, correct complete-batch accounting, timeout fallback legality, and no RNG/state leakage. Compare each model utility to the existing frozen M673 native evaluator on the exact same root/action/rack/model/seed.
2. Compile a release Rust extension and run parity against the Python adapter where both paths are available.
3. On 24 newly generated local NWL23 states (four local random-play trajectories, six phases per trajectory; local seeds 6951001-6951004; not M673/M683/M686/M687/M694 roots), run a label-free runtime pilot. Both policies must complete legal moves; treatment must complete at least one full batch on at least 90% of eligible decisions, and the 99th-percentile deadline overrun must be <=250 ms. If this fails, stop as feasibility failure; do not reserve game seeds.
4. Freeze all implementation, binaries, opponent versions, harness, configs, analysis, and seed map before the screen.

## Fresh competitive evaluation

- Opponents: pinned `macondo-hasty`, `macondo-simming`, and `macondo-elite` configurations. The local `macondo-elite` bridge is SIMMING_BOT-backed; report it as a separate configured rung but do not treat it as an independent engine family.
- Paired seeds, treatment/control seat swaps, same initial tile deal, NWL23, identical rules and Macondo binary/config within each profile. Each seed cluster has two games with Mitsake seats reversed.
- Screen: five fresh seed clusters per profile (15 clusters, 30 games), 2-hour wall cap. One run only. Stop for integrity/correctness failure or if the stratified paired treatment-minus-control spread is <= -20 points/game; otherwise continue because five clusters/profile are not a strength test.
- If screen integrity passes, confirm on 10 further fresh clusters/profile (30 clusters, 60 games), with a 4-hour wall cap. Screen and confirm reported separately; confirm is the primary estimate. Do not pool screen into confirm.
- Primary metric: equal-profile-weighted treatment-minus-control mean spread per game, with a two-sided 95% paired bootstrap interval resampling seed clusters within profile. Report profile-specific estimates and intervals, win/draw/loss, score spread, compute, deadline/fallback, and integrity. No claim of general competitive superiority unless the confirm interval's lower endpoint is above zero; even then this is exploration-only and does not clear rung 13.
- Falsification: a confirm 95% CI upper endpoint below zero is evidence of harm. CI spanning zero is inconclusive. A result is invalid if seed pairing, seat swap, root support, model/action calls, legal-move, budget, opponent identity, or artifact integrity fails.

## Seed and data policy

No M695 seeds are reserved or consumed at preregistration. After all gates and source freeze, reserve one fresh block starting at the seed ledger's next unused seed **20296418**, in disjoint screen and confirm ranges, with profile/game mapping recorded before execution. Do not reuse M673 positions, outcomes, matrices, source seeds, M694 fixtures, or any prior heldout panel. Do not inspect Macondo hidden racks or alter frozen support/thresholds after screen results.

## Evidence and provenance

M673's fixed 32-world/model diagnostic was inconclusive (heldout treatment-minus-baseline worst-case regret +0.554, game-cluster 95% CI [-0.825,+2.497], five selector changes among 15 roots). Its full selection workload was too expensive for a live decision. Existing timing pilot averages were 22.3 ms/call for `max_score`, 22.5 ms for `score_top3_uniform`, and 28.2 ms for `equity_softmax_all`; the equal-call M673 complete selection workload projects to about 2.32 hours across 30 roots before the independent reference evaluations. These measurements motivate complete-batch truncation under a fixed live budget. They do not establish treatment strength or per-turn feasibility.

No external source code is incorporated. This is a new compute-capped application of M673's frozen policy rule; local M673 values remain closed to tuning. External references, if used later, must be logged with exact URLs/versions and transfer notes before implementation.

## Amendment 01 — local feasibility runner repair (before replacement local seeds)

The first local pilot invocation used seeds 6951001-6951004 but produced no artifact before it was interrupted at the session execution boundary. Those seeds are retired and must not be rerun or mined for positions/timing. The run had no streaming checkpoints, so there are no recoverable row measurements. Source inspection found the pilot included ply 30 without checking exact-endgame eligibility; the baseline can enter an unbounded exact solver because this local pilot did not configure its separate total-decision deadline. Exact-endgame positions do not exercise the reply selector and are excluded from this feasibility gate.

Repair the pilot to sample plies 0, 6, 12, 18, and 24 only, skip any state where the registered exact-endgame path applies, and flush one public timing/counter row after each policy decision. Use fresh local trajectories 6951011-6951014, maximum 20 eligible roots, with a 600-second wall watchdog and no replacement after watchdog/error. All original legal-move, batch-rate, and overrun thresholds remain unchanged. This repairs runtime measurement only; it does not alter the playing hypothesis or competitive evaluation criteria. Freeze the amended preregistration and corrected runner before invoking the replacement frame.
