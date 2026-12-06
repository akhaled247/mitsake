# M914 preregistration: adaptive six-ply late-game continuation screen

**Status:** preregistered exploratory comparison. No M914 Macondo game seed has been invoked. No default, champion, or EX-182 setting can change from this screen.

## Question and rationale

M794's adaptive four-ply screen estimated a +6.0-point paired spread difference over fixed depth two (eight seed clusters; 95% cluster-t interval [-26.32, +38.32]), which was inconclusive. M795/M796's six-ply screens were interrupted by Windows Modern Standby and yielded no valid comparative estimate. The present cloud host resolves that execution issue. The treatment follows Macondo v0.13.9's phase-dependent `simPliesFor` behavior by extending sampled continuations to six plies when the unseen tile horizon is 9-14; it remains depth two outside that band.

M913 was stopped under its frozen first-runtime-failure rule after seed 20297672 passed integrity and the executor disconnected during the control arm of seed 20297673. M913 outcomes were not analyzed. This new screen uses only fresh seeds and has no pooling, retuning, or outcome-based change from M913.

**H1:** At equal root-generation, candidate, trial, and parallel worker settings, adaptive six-ply continuation in the 9-14 unseen-tile band improves spread over fixed depth two without materially increasing total Mitsake thinking time per game.

## Arms and compute controls

- Both arms use NWL23; pinned Macondo v0.13.9 SIMMING_BOT; WESPA standard rules and double going-out adjustment; identical cloud host; 12 candidate width per ranking with `equity_score_union` (maximum 24 distinct roots); 8 trials per root; Rust depth-two court; uniform hidden-rack sampling; max-score reply; legacy utility; flat clock; uniform allocation; exact-endgame threshold six; parallel legacy-fixed rollouts with four workers; no total decision deadline; 6,000ms internal rollout cap.
- Control uses depth two on every eligible search decision.
- Treatment differs only by enabling adaptive late depth six when `9 <= bag_count + opponent_rack_size <= 14`; it remains depth two elsewhere. Exact endgame and bagless routing are unchanged.
- Twelve fresh seed clusters, two seat-swapped games per arm and cluster (48 games). The same seed and initial racks/ordered bag pair arms within each cluster. Arm order alternates by cluster. Seed-cluster is the independent analysis unit.
- The 12-cluster screen is exploratory and cannot promote production. A positive result requires a separate preregistered confirmation on untouched seeds.

## Integrity and stopping rules

Before invoking a seed: validate the complete seed frame; freeze source, native binary, lexicon, opponent/helper binaries and configuration, master seed, preregistration, reservation, runtime/hardware, and analyzer; then run an exact-command zero-game preflight. Preflight must confirm NWL23 (196,601 words), correct arm configurations, four effective Mitsake workers, four Macondo SIMMING threads, and a six-position seedless feasibility pilot covering unseen counts 9-14 with legal moves, depth-six dispatch, no cap hit/fallback, and complete trial accounting.

Each game must terminate naturally, preserve the same seed and seat swap, have matching paired initial rack/bag fingerprints, valid complete telemetry, and root-list parity whenever corresponding public root states match. Per-decision diagnostics must record unseen count and actual effective continuation depth. Every treatment decision with unseen count 9-14 must report depth six; every other depth-two decision must report depth two. Check decision cap/fallback counters and tile/rack integrity. Stop on first integrity or runtime failure; no retries, replacements, or seed pooling. Maximum 3,600s per arm, 7,200s per cluster, and 24h total. Analyze outcomes only after all clusters pass integrity or a frozen stop closes collection.

Reserved seeds: **20297684-20297695**. These are fresh relative to all M912 and M913 invoked or retired seeds. No outcome peeks, replacements, or reuse of M795/M796 or M913 outcomes.

## Frozen analysis and advancement gates

For each seed cluster, compute the treatment-minus-control mean spread over its two seat-swapped games. Report the paired mean and two-sided 95% Student-t interval. Also report each arm's absolute mean spread with cluster-t intervals; game-level W/D/L; total Mitsake decision-wall milliseconds per game; process CPU and helper CPU separately; geomean treatment/control thinking-time ratio with one-sided 95% t upper bound on log ratios; search-depth activation, complete/fallback trials, cap hits, decision deadlines, and full-game wall time.

The exploratory screen clears its development strength gate only if paired spread is at least +8 points and its two-sided 95% cluster interval lower bound is above zero; treatment absolute mean spread must be at least +10 with lower bound above zero. It clears efficiency noninferiority only if the one-sided 95% upper bound of the geometric treatment/control thinking-time ratio is at most 1.10. All integrity gates must pass. Even if every gate passes, do not promote from this screen; reserve an independent confirmation first. A mean gain with an interval crossing zero is inconclusive. An interval upper bound at or below zero is evidence against the registered comparative hypothesis. Resource or correctness failures are feasibility failures, not strategic falsification.

## Source basis

Behavioral reference: Macondo v0.13.9 `ai/bot/elite.go`, `eliteBestPlay` and `simPliesFor`, https://github.com/domino14/macondo/blob/v0.13.9/ai/bot/elite.go. The six-ply continuation is an attributed behavioral reimplementation; no Macondo source or lexicon data is copied. The M795/M796 implementation and identical-world tests establish the existing opt-in six-ply path. M914 adds observable per-decision depth and unseen-tile telemetry so treatment dispatch is auditable in complete games.
