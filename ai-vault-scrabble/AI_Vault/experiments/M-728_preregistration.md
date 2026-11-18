# M728 preregistration: profile-conditioned reply policy at a feasible decision budget

**Date:** 2026-11-17. **Primary family:** Opponent action or reply policy (streak 1 after M727 Belief state). **Secondary family:** Search compute/runtime. **Class:** competitive exploration; not an official promotion confirmation.

## Question and hypothesis

Does sampling depth-2 opponent replies from the frozen M704 profile-conditioned full-legal-action softmax improve Mitsake's competitive score spread against the matching Macondo profile, relative to the current deterministic max-score reply model, under identical root support, trial count, and per-decision wall budget?

M704 selected T2/T2 for HASTY and T6/T6 for SIMMING; the shared reference is T4/T4. M706 registered the same policy family but stopped before Macondo games because its 1,200ms local whole-decision gate failed for every arm, including max-score, and its Tier2 script ran before all Tier1 probability checks. M728 changes the tested resource regime to a fixed 6,000ms per-decision cap, above the observed M706 p95 (2,704ms), and completes correctness before runtime. M706 produced no competitive value or target labels; its seeds remain unused and are forbidden for M728.

Prediction: at equal settings, the treatment's mean paired final-spread difference versus max-score is positive overall and at least +8 points, with a 95% paired interval lower bound above zero. The shared-T4 arm is a diagnostic control. A one-reply profile map that only changes modeled reply distribution but does not improve game spread is not a strength gain.

## Arms and fixed configuration

Run four arms per profile, otherwise identical:

1. **Current control:** `reply_eval=max_score`.
2. **Shared policy control:** `equity_softmax_stream`, T4.
3. **HASTY map:** `equity_softmax_hasty_stream`, using M704's frozen T2/T2 map.
4. **SIMMING map:** `equity_softmax_simming_stream`, using M704's frozen T6/T6 map.

Use the pinned NWL23/Macondo v0.13.9 panel, native Rust engine, `equity_score_union`, 12 candidates, eight depth-2 trials, legacy rollout utility, and `rollout_depth_ms_cap=6000`. Use the same decision cap and all other EX043 options for every arm. Profile maps are fixed independently by the opponent block; no M704/M705 outcomes or M727 diagnostic values may tune or select the treatment. Root action/candidate policy and trial count are identical. Report actual full trials, cap hits, decision latency, and total wall time to expose any remaining compute asymmetry.

## Tiered procedure

**Tier 1 correctness:** reuse the M706 native semantics only after rerunning the profile-reply focused Python tests, the independent softmax oracle checks at T2/T4/T6, EX043 CLI validation, and the Rust `streamed_reply_temperature` tests. Verify exact public phase/profile map: HASTY 2 and SIMMING 6 in both phase bins. Check each SearchAgent arm returns a legal move and is deterministic under a fixed state/seed. No production defaults change.

**Tier 2 local runtime:** use 20 fresh local NWL23 Greedy-generated roots, seeds 7280001-7280020, in four arms. Require all 80 moves legal; no arm may exceed the registered 6,000ms per-decision cap; each treatment's median full-trial throughput ratio versus max-score must be at least 0.80. If any gate fails, stop before target reservation. Freeze source, native binary, fixture output, and runtime before collection.

**Tier 3 paired Macondo screen:** only after Tier1, Tier2, pinned-runtime verification, source freeze, and seed reservation. Use 30 fresh seeds per profile: proposed HASTY 20296758-20296787 and SIMMING 20296788-20296817. Each seed runs all four arms; seat alternates by seed index identically across arms. One total 7,200-second collection cap. Require at least 29 complete four-arm seed blocks/profile, zero legality/replay failures, zero helper failures, no treatment-specific missing games, exact pinned opponent/lexicon identity, and matched seed/seat schedule. Any launched-block failure invalidates the whole block; no replacement seeds.

## Outcomes and analysis

Primary metric: treatment-minus-max-score final spread, paired by seed and weighted equally across HASTY and SIMMING. Each profile-specific treatment is evaluated only against the corresponding opponent profile; report the equal-profile aggregate and each profile separately. Use 20,000 paired game-seed bootstrap replicates, resampling within profile with PCG64 seed `72820261117`.

Advancement signal requires integrity and runtime gates, at least 29/30 complete paired seeds/profile, aggregate mean at least +8 spread points, aggregate 95% lower endpoint above zero, and neither profile's 95% interval wholly below zero. Shared-T4 is secondary. This is exploratory evidence only; official champion promotion requires the independent EX-182 court.

Evidence against this tested package: with integrity and resource gates passed, the aggregate 95% interval upper endpoint is at or below zero. Otherwise classify as inconclusive or infeasible as specified. Do not refit maps, change the seed frame or confidence threshold after observing outcomes, or repeatedly test the same cohort.

## Source and seed provenance

M704 selected-model checksum: `044768d7ed00559e5ec48f5e2d2fb154641d5133fe843e6383f623f53db14177`. M704's predictive result pertains only to the two pinned Macondo configurations and does not establish playing-strength transfer. The M706 profile reply code is an opt-in implementation reference; no source from Macondo, Quackle, or other GPL software is copied. Proposed M728 seeds are not reserved and may not be invoked until all pre-data gates and a complete freeze pass. M727's quarantined local values are forbidden. No production/default/champion/EX-182 change is authorized.

## Reproduction

Commands, exact runtime hashes, and the seed reservation artifact will be recorded in the Tier1/Tier2/freeze/collection records before any proposed M728 seed is used.
