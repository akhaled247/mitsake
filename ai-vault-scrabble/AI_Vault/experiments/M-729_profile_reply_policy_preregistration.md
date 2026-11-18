# M729 preregistration: independent profile-conditioned reply-policy evaluation

**Date:** 2026-11-17. **Primary family:** Opponent action or reply policy (streak 2 after M728). **Exception:** same-family follow-up because M728 collection failed before any treatment arm or usable panel output; resolve the unanswered mechanism on entirely fresh seeds under a repaired collector. **Class:** independent exploratory strength reproduction; not champion confirmation.

## Question and hypothesis

Does sampling the frozen M704 profile-conditioned depth-2 opponent reply distribution improve Mitsake's paired score spread against the matching Macondo profile relative to deterministic max-score replies, at the same root support, requested native trial count, and decision cap?

M728 did not test the algorithm: its first HASTY max-score control stopped during game 29 after 28 logged games, before any treatment arm, with no panel JSON. Its partial spreads are quarantined. M729 is a new, independent cohort; it must not read, reuse, pool, or tune from the M728 partial log or seeds.

## Frozen arms and configuration

Per profile, compare four arms:

1. `max-score`: current deterministic max-score reply control.
2. `shared-t4`: `equity_softmax_stream`, T4.
3. `hasty-t2`: `equity_softmax_hasty_stream`, M704 HASTY T2/T2 map.
4. `simming-t6`: `equity_softmax_simming_stream`, M704 SIMMING T6/T6 map.

Use the same panel configuration as M728: NWL23, Macondo v0.13.9 with the pinned CGP helper, Rust search, `equity_score_union`, 12 candidates, eight depth-2 trials, legacy rollout utility, and a 6,000ms per-decision rollout cap. All other EX043 options, seat alternation, root policy, opponent version, helper settings, and analysis code must match M728. Changes are allowed only for supervisor invocation, atomic status persistence, unbuffered child output, and improved failure diagnostics; no game-policy or scoring behavior may change. Freeze source and binaries after parity/correctness checks and before seed reservation.

## Cohort and seed policy

Use 30 fresh seeds per profile, every seed run in all four arms. Proposed ranges: HASTY 20296818-20296847; SIMMING 20296848-20296877. These ranges remain unreserved until the M729 freeze and overlap audit pass. Alternate Mitsake seat by seed index identically across arms. Use no M728 seeds and no replacement seeds. Any incomplete arm invalidates its entire paired profile block; stop the one-shot collection and preserve all panel states/logs.

## Tiered gates

**Tier 1:** repeat M728 focused reply-policy tests, profile map checks, Rust streaming-softmax tests, exact arm CLI validation, supervisor state/hash tests, and deterministic legal-move checks. All subprocess error paths must preserve exit code and bounded output tails. No seed or outcome data.

**Tier 2:** use a new seed-free 20-root × 4-arm runtime fixture; M728 fixture seeds 7280001-7280020 are retired and must not be reused. Require 80/80 legal actions, zero 6,000ms overruns, and treatment median full-trial throughput at least 0.80 of max-score. Report complete trials, cap hits, latency, and supervisor state. If any gate fails, stop before target seed reservation.

**Freeze/reservation:** verify source, Rust binary, Macondo runtime/helper, lexicon, supervisor runner, seed ranges, and analysis hashes. Require an atomic outer manifest and one atomic supervisor state plus log hash per arm. Validate success, nonzero empty-output failure, timeout, and stale-worker reconciliation using fake commands only. Reserve seeds only after all checks pass.

**Tier 3:** collect all four arms × two profiles × 30 games in one one-shot run under a 7,200-second total wall cap. Every child must be unbuffered, supervised, and terminally recorded. If interrupted, reconcile worker PIDs and persist `INTERRUPTED`; never silently resume an arm. Require at least 29 complete paired seeds/profile, zero legality/replay failures, zero helper failures, no treatment-specific missing games, pinned profile/lexicon identity, matched seed/seat schedule, and no decision-cap violation. Any failed launched profile block ends collection; no replacement.

## Primary metric and advancement rule

Primary metric is treatment-minus-max-score final spread paired by seed, with equal weight across HASTY and SIMMING profiles. Compute 20,000 paired game-seed bootstrap replicates, resampling within profile with PCG64 seed `72820261117`. Report both profile-specific effects and the equal-profile aggregate, full trial counts, cap hits, per-decision latency, and all worker states.

Advancement signal requires collection integrity, at least 29/30 complete paired seeds/profile, aggregate mean at least +8 spread points, aggregate 95% lower endpoint above zero, and neither profile's interval wholly below zero. This is exploratory evidence only; official champion promotion still requires the independent EX-182 court. The registered evidence-against condition is aggregate 95% upper endpoint at or below zero after integrity/resource gates pass. Every other result is inconclusive or infeasible, as applicable.

## Falsification, provenance, and stop rules

The tested package is falsified for this target if an integrity-passing, adequately powered result has aggregate upper endpoint at or below zero. Runtime/integrity failure does not falsify the playing mechanism. Do not refit maps, change sample size, alter thresholds, pool M728 partial outcomes, reuse seed blocks, or repeatedly inspect the same cohort. No production defaults, champion, ladder rung, or EX-182 changes are authorized.

M704 selected maps are frozen at SHA-256 `044768d7ed00559e5ec48f5e2d2fb154641d5133fe843e6383f623f53db14177`. M728 provides the exact prior treatment/configuration and protocol-failure record, but its partial outcomes are excluded. The method is motivated by M704's heldout action-prediction result; that predictive result is not evidence of playing strength. No external code is copied.

## Reproduction

After source/Tier 2 freeze, record the exact one-shot runner command, child commands, runtime hashes, seed reservation, and manifest paths in the freeze and collection artifacts. Do not run any proposed target seed before those artifacts cross-reference the preregistration.
