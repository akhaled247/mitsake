# M776 preregistration: direct-telemetry M752 confirmation

**Status:** preregistered before seed reservation and invocation.  
**Purpose:** repeat the exact M752 16-worker package versus pinned Macondo v0.13.9 SIMMING under the established fresh-cluster confirmation criteria, replacing sampled helper CPU identity with direct retained-handle records.

## Evidence and hypothesis

M755-M760 did not provide supported joint strength/efficiency superiority for the M752 package. M770 attempted a fresh 32-cluster confirmation but stopped after 26 integrity-valid clusters when a 10-ms process-tree sampler observed 22 helpers for 23 Macondo turns at seed 20297298; its outcomes remain unopened and its full seed block is retired. M771 measured 450/450 process detection but did not produce sub-10-ms processes; sampled CPU was 80.6% of direct-handle CPU. M772 direct telemetry parity passed five fixture pairs but the runner violated its 30-second CPU cap, so it is resource-invalid. M773 found one multi-thread output mismatch, while M774 found exact repeatability/parity on two single-thread synthetic openings. M775 passed the native CPU watchdog and timeout controls. The direct telemetry path is opt-in; ordinary helper launches remain `subprocess.run`.

**H1:** the frozen M752 package has a general playing-strength advantage of at least 10 spread points/game over pinned Macondo v0.13.9 SIMMING, with a lower cluster-level 95% t bound above zero, while consuming less total decision wall (one-sided 95% upper bound on mean log ratio below zero).

This remains a single fixed confirmation. No interim outcome analysis, stopping, retries, or replacement seeds.

## Frozen treatment and opponent

Mitsake package: NWL23, Rust engine, 12 `equity_score_union` candidates, 8 trials/root, rollout depth 2, 6000-ms rollout cap, 16 workers, `legacy_fixed` parallel root policy, uniform depth-2 allocator, exact-endgame threshold 6, persistent-worker reuse off, root-work trace unset; other settings as M755/M770. No production default or champion change.

Opponent: pinned Macondo v0.13.9 SIMMING_BOT, NWL23, 16 simulation threads on this 16-logical-CPU host, standard Stop99/endgame configuration. Use a frozen fixed `MACONDO_BOT_MASTER_SEED` and clear decision-time overrides; the helper derives a deterministic per-CGP seed. This explicit seed policy improves reproduction and is recorded as a configuration detail of M776. The per-helper 600-second operational timeout and 1800-second per-cluster watchdog are fault containment, not the opponent's thinking budget. The direct telemetry path records process ID, lifecycle and CPU; no helper CPU cap is enabled during games. Telemetry rows are appended without per-call fsync to minimize observer overhead; missing/incomplete rows invalidate a cluster.

Run serially on identical hardware/worker count. M776's raw Macondo decision wall includes synchronous telemetry cost and may favor Mitsake; report it as measured. Amendment 01 adds a conservative adjusted-denominator sensitivity gate based on per-call direct process wall.

## Seeds, integrity and collection

Reserve 32 fresh official Macondo seed clusters 20297304-20297335, two games per cluster with seat swap and initial agent racks preserved (64 games). Require at least 28 complete integrity-valid clusters for a summary. Stop on the first cluster integrity failure; retire the entire remaining reserved block without replacement. A per-cluster watchdog is 1800 seconds. The serial collector may expose only seed, elapsed time, exit status, turn count, direct helper count/call count, and integrity booleans. It must not read/persist panel spreads, wins, scores, or outcomes in its progress log. Analyze outcomes once, only after all 32 scheduled clusters complete or a registered stop occurs; summarize only if at least 28 complete integrity-valid clusters exist.

A cluster passes helper integrity only if the count of `agent_id=macondo-simming` turn rows equals the number of complete direct helper trace rows; every row has a unique `(PID, create FILETIME)` identity, valid create/exit times, nonnegative CPU, zero return code, no timeout, no CPU-cap termination, and a unique mapping to one helper call. Two games, both seats, all agent turns, legal completions, CGP protocol, candidate/trial/depth/allocator settings, rack preservation and process statuses must also pass the frozen M770 checks. Multi-thread move text need not equal a separate run because scheduling can vary; this is a one-arm opponent comparison and the helper input config is fixed.

If fewer than 28 clusters pass, report feasibility-inconclusive and do not inspect outcomes. No criterion, seed, or package change after invocation.

## Outcomes and fixed gates

Preserve M770 criteria exactly. Primary strength: cluster mean search-minus-Macondo spread over two seat-swapped games, two-sided 95% Student-t interval; pass requires mean >= +10 points/game and lower endpoint > 0. Primary efficiency: cluster ratio of total Mitsake to Macondo decision wall; analyze cluster log ratios; pass requires one-sided 95% t upper bound on mean log ratio < 0. Process CPU is secondary. Joint research claim requires >=28 valid clusters and both primary criteria. No champion/default or promotion-court changes follow from this experiment.

Power estimate remains the M770/M755 calculation: paired-spread SD 61.84 and development mean +35.125 from four clusters imply approximately 87.5% two-sided 5%-level power at n=32 under a normal cluster model; uncertainty is high. No interim peeking.

## Reproduction and provenance

Seed reservation, runner/aggregator, engine/native binaries, Macondo binaries/data, preregistration, Python version, host and all required source hashes will be frozen before seed 20297304. Macondo is GPL-3.0; no code copied. M770 seeds 20297272-20297303 stay retired. If a technical mismatch occurs, stop before opening any game outcome and preserve raw artifacts.


## Amendment 01 ? observer-overhead sensitivity and total budget

**Recorded after preregistration/reservation but before any M776 game invocation or outcome access.** Direct process instrumentation adds synchronous post-exit query and trace-write work to the Macondo agent's measured decision wall. That could make the Macondo denominator larger and favor Mitsake. Preserve the original M770 primary raw-decision-wall criterion unchanged, and add a stricter sensitivity gate: for every Macondo turn, compute `outside_process_ms = max(0, decision_elapsed_ms - 1000 * direct_helper_wall_seconds)`. Subtract the sum of this full residual (which includes ordinary wrapper overhead as well as telemetry overhead) from Macondo decision wall, producing a conservative lower bound on its denominator. Report raw and adjusted ratios. A joint research claim requires the original raw efficiency criterion and the identical one-sided 95% log-ratio criterion on this adjusted denominator both to pass. This additive gate cannot turn a raw failure into a pass; it can only reject a borderline result. All strength thresholds, seeds, package and sample requirements remain unchanged.

Resource bound: cap the full serial collection at five hours. This is informed only by integrity fields in the retired M770 process records (27 records, median cluster wall 292.6s, maximum 1000.05s, total 2.66h); no M770 panel/outcome data were opened. Do not start a new cluster unless a full 1810-second cluster budget remains. If the total bound stops collection, retire all uninvoked reserved seeds and do not analyze outcomes unless at least 28 complete integrity-valid clusters exist and the registered stop rule permits summary.


## Amendment 02 ? seedless launch preflight

**Recorded before M776 source freeze and before any official seed invocation.** Because the cluster runner and fixed Macondo master seed are new, add one seedless NWL23 opening-CGP helper smoke using the same pinned helper, 16-thread setting and fixed master seed. Require one complete direct process trace, exit code zero, valid lifecycle/CPU fields and no watchdog/timeout. Store only integrity/timing fields and a response digest; do not store/review the move or treat this as a game. It does not consume or replace any official seed and is excluded from all strength/efficiency statistics. If the smoke fails, stop before seed 20297304; preserve reservation and diagnose without opening outcomes (none exist). No other M776 treatment or criterion changes.
