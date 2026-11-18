# M665 common decision-budget correction

**Date:** 2026-11-16, before M665 implementation, state collection, or oracle evaluation.  
**Status:** Prospective preregistration amendment; no state or result access.

## Source audit and correction

Review of the frozen M595 EX-182 command revealed that it sets a 1,200ms depth-2 rollout cap and exact threshold six, but **does not set a total-decision deadline**. M665's initial wording that threshold eight would use the "existing M595 total-decision deadline" was inaccurate. The EX-182 court and M595 package remain unchanged; M665 is a diagnostic under a common, explicitly bounded decision budget.

Both M665 arms will use the M595 E4+S8 search parameters (Rust depth 2, 8 base trials, 12 candidates, 1,200ms rollout cap, uniform rack model/allocation, max-score replies, legacy utility/transition, spread objective, score-sacrifice guard, candidate pool `equity4_score8_budget96`) and **the same 2,000ms total-decision deadline**, 50ms decision reserve, and cooperative move-generation deadline. The only between-arm strategic difference is exact-endgame threshold six versus eight. The treatment uses the native bounded exact solver; if it cannot complete in the shared remaining budget, the agent must return its legal fallback. This common deadline is added to both arms and is not represented as a M595 or official EX-182 setting.

The preregistered p95 latency ceiling remains 2,000ms, with zero illegal actions and zero missing legal fallbacks. Record overruns as integrity failures. The 1,200ms rollout cap remains unchanged in both arms. Exact-root oracle regret and thresholds are unchanged. The study can support only a mechanism/compute-feasibility conclusion; any strength inference still requires the separately frozen EX-182 court.

## Consequential limits

Because M595 itself has no total deadline, M665 will compare the two thresholds under a newly bounded M595-style diagnostic, not claim a direct replication of the official M595 package. The new common cap is necessary for fair control/treatment cost and safe exact-search fallback. No M595 defaults, official court definitions, or promotion thresholds are changed.

## Frozen root sampling rule

The collector will retain every eligible bag-empty root, but primary evaluation selects **one root per game**. Before collection, assign each seed to target rack-count stratum seven or eight by seed parity (even seeds target seven; odd seeds target eight). Select the earliest eligible root in that stratum; if none exists, select the earliest root in the other stratum. This is based only on public eligibility, seed, and turn order before move values, and applies identically to development and held-out groups. Other captured roots remain archived but are excluded from primary metrics. This caps within-game domination and keeps the oracle/runtime within the registered cohort caps. The 24-group floor counts distinct games in the primary root sample.

## M665 statistical analysis amendment (before implementation freeze)

For each primary root define improvement as `control_exact_regret - treatment_exact_regret`; positive values favor threshold eight. Use the arithmetic mean across complete primary game groups. Estimate the 95% interval with a two-sided percentile cluster bootstrap: resample game groups with replacement, 10,000 replicates, NumPy `PCG64` seed `6655001`, and the 2.5th/97.5th percentiles. The point gate is mean improvement >=2 spread points and the interval lower bound >0. Compute the >=10 regret tail fractions on those same complete groups; treatment must be no higher. p95 latency is the nearest-rank empirical 95th percentile across all primary treatment decisions, including fallbacks. Incomplete/invalid root groups are excluded from paired estimates and reported; the >=24 floor applies to complete groups. No interim held-out analysis or replacement of incomplete groups is allowed.

## Independent implementation cross-check amendment

For the first five primary roots in ascending `(seed, ply)` order, compare the independent Python minimax root best value with the Rust bounded exact solver. Give each Rust check 650 ms, threshold eight, root order zero, and no completed-root-action preservation. Require full completion and exact best-value agreement; compare the Rust selected action's canonical placement identity against the independent oracle's optimal-action set. A timeout, disagreement, or illegal action fails the cross-check gate. These five checks are additional diagnostic cost and are included in the 1,800/2,400 second aggregate analysis caps.

# M665 oracle-feasibility amendment (before any complete root value)

The first unpruned exact-oracle feasibility probe on the first development root had 181 legal root actions and exhausted a 5,000-node cap in 7.1 seconds including process/lexicon initialization. The initial full-action oracle and 150,000-node cap cannot yield the preregistered 24 completed game groups inside the 1,800-second development cap; the first scheduled analysis was interrupted before any complete root value, arm result, or output row was written. This is a compute-feasibility failure of the oracle implementation, not evidence about threshold eight.

Replace the full legal-action value vector with an independently implemented, move-ordered alpha-beta oracle. For each root, compute the exact minimax best value and exact minimax values of the two actions selected by the frozen threshold-six and threshold-eight agents. Regret remains `exact root best - exact chosen-action value`; no other primary metric or threshold changes. Search shared exact transpositions, but store only fully resolved values; never treat alpha-beta cutoffs as exact. Order root-side actions by descending immediate score and opponent-side actions by ascending immediate score, with canonical action identity as a stable tie-break. Use the 150,000-node cap across best-value plus forced-action searches for that root, and the existing cohort wall cap. If the exact best or either selected-action value is unresolved, mark the game group incomplete.

The five fixed cross-check roots additionally require the Rust bounded solver to complete within 650ms, agree on exact root best value, and have its selected action independently verified at the same optimal value. This amendment reduces only unnecessary oracle work on actions neither arm selected. It does not change candidate selection, search arms, budgets, or held-out gates. Keep the interrupted `analysis_freeze.json` as an audit record; the amended development analysis uses an append-only retry freeze and writes its results once.
