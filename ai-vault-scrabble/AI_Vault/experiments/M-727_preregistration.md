# M727 preregistration: posterior rack beliefs and root decision value

**Status:** Registered before M727 implementation and fresh data collection  
**Date:** 2026-11-17  
**Primary family:** Belief state, rack inference, and hidden-information modeling  
**Family streak:** Belief state: 2 (M705 then M727; M726 was Root candidate support)  
**Secondary family:** Compute allocation and measurement infrastructure

## Question and causal hypothesis

Does conditioning a fixed-size sample of physically possible opponent racks on the opponent's observed play change root move selection in a way that improves held-out decision value against the actual hidden rack, compared with uniform physical-rack sampling at the same native action-evaluation count?

The mechanism is **decision-level use of belief mass**, not rack-composition prediction: after our previous move and the opponent's observed move/refill, generate one shared fixed set of physical residual-rack/refill proposals. Weight each by the complete pre-play rack physical multiplicity correction to obtain the uniform physical-prior arm; multiply those same weights by the normalized action-policy likelihood to obtain the posterior arm. Average root action values over each resulting current-rack distribution and common bag draws. Select one action per arm, then grade the selected actions on independent common bag draws conditioned on the actual opponent rack. Include the actual-rack oracle as an upper-bound diagnostic. The root action set and all evaluation budgets are shared and frozen.

The sampler must draw the same physical residual-rack/refill proposal worlds for both arms and apply the exact importance correction for the physical prior conditioned on the observed played tiles; it must not compare different proposal support or silently discard low-weight samples. Likelihoods use the frozen M704 profile maps with a predeclared equal mixture of the HASTY and SIMMING action models. No profile is inferred from M725 data. Mixture components are averaged as probabilities for each proposed rack before normalization. The correction and both resulting distributions must first pass an independent exhaustive physical-subset oracle, as required by amendment 02.

This materially differs from M642/M705's rack-composition scoring and M725's profile identification: M727's primary endpoint is whether belief-guided *action choice* is better on disjoint validation worlds. Existing code paths and prior work are not evidence for this causal effect.

## Population, states, and split

The first stage is a seed-free, outcome-blind feasibility fixture generated locally. It may check legal transitions, posterior normalization, support coverage, work counts, and latency only. It cannot estimate strategic benefit or tune the model.

Only after the fixture and integrity checks pass may fresh roots be collected from pinned Macondo v0.13.9 HASTY and SIMMING panels. Each eligible root must include the public view immediately before our prior move, that move, the opponent's subsequent observed action, the current public view, and the actual opponent rack at the current root. The rack is sealed from inference and action selection until labels are released for scoring. No M642, M705, M725, or earlier experiment roots, labels, or seed frames may be reused.

Target profile, seat, game phase, and bag-size strata will be frozen before reservation. The target cohort will use at least 40 eligible roots/profile, with a maximum of 100 collected games/profile and a support floor of 30 complete roots/profile. If those floors are not met, stop and report feasibility/support failure without replacement seeds. Split roots by game into discovery (one third) and held-out confirmation (two thirds); only the discovery split may be used to resolve implementation defects or choose a fixed sample size. Confirmation labels remain sealed until source, parameters, seeds, action support, and analysis code are frozen.

## Arms and compute matching

For every root, use a frozen legal root action set of at most 12 candidates, selected by the current SearchAgent candidate policy before hidden rack labels are opened. Preserve the same canonical action list across arms.

- **Uniform control:** 64 shared proposal draws, weighted by complete old-rack physical-subset multiplicity correction, yielding the exact physical-prior target in expectation.
- **Posterior treatment:** the same 64 proposal draws and correction weights, additionally multiplied by the M704 equal-profile mixture likelihood for the opponent's observed previous play.
- **Oracle diagnostic:** actual current opponent rack supplied at inference/evaluation. Oracle is not a candidate promotion arm.

Each arm receives 64 native depth-2 evaluations per root action for action selection, using common per-root bag-draw random seeds across arms and candidates. The exact number of completed/failed calls, proposal count, effective sample size, duplicate racks, and elapsed inference time are logged. If weighted sampling has fewer than 16 positive-weight unique racks or ESS below 8, the treatment is classified unsupported on that root; it is not silently replaced with uniform. No early stopping or unequal call count is allowed.

After selection, evaluate each arm's chosen action on 256 independent common validation bag draws with the actual opponent rack fixed. The oracle-selected action is evaluated on those same validation draws. Discovery and validation draws use disjoint frozen seed namespaces. Match the number of native calls per selected action; abort a root on any call-count mismatch.

## Outcomes and decision rules

**Primary metric:** root-level mean paired validation value difference, posterior-selected action minus uniform-selected action, in points from the native legal-state depth-2 diagnostic. Report the mean and game-cluster bootstrap 95% interval, overall and by profile and bag phase.

**Advancement gate:** integrity passes; at least 30 complete roots/profile and at least 80% posterior-supported roots overall; posterior-minus-uniform point estimate is at least +0.25 points/root and its 95% interval lower bound is above zero; neither profile nor the high-bag stratum has a 95% interval wholly below zero; p95 posterior-inference time is no more than 500 ms/root. This is a diagnostic advancement gate only, not playing-strength or champion evidence.

**Evidence against:** on supported roots, the 95% interval upper bound is below zero, or the oracle shows measurable headroom while posterior treatment is worse than uniform by at least 0.25 points/root. Otherwise classify as inconclusive or feasibility-limited. Report support and oracle headroom even if the primary gate fails.

## Integrity, falsification, and stops

Reject the run for any illegal/inconsistent transition, rack-label leakage, non-normalized posterior, duplicate/count error, source/config/hash mismatch, arm-dependent root support, validation seed overlap, unequal native calls, incomplete root serialization, or clock timeout that differs by arm. Stop before fresh collection if the seed-free high-bag fixture exceeds 500 ms p95, loses posterior support, or cannot match native call counts. Do not tune on held-out labels, replace stopped roots, or change thresholds after outcomes are observed.

This hypothesis is falsified as a useful decision mechanism if a well-powered, integrity-passing held-out result has no positive value relative to uniform while the oracle demonstrates headroom. If the high-bag fixture fails, that falsifies this implementation/budget's feasibility, not all belief-state methods.

## Compute, reproducibility, and promotion boundary

Fixture cap: 120 seconds wall time and 2 GiB peak RSS. Collection cap: 7,200 seconds wall time. Freeze Python/Rust sources, native extension, model maps, binaries, lexicon, runtime environment, seed manifests, and scoring scripts before target labels are collected. Preserve all raw events and hashes. No production defaults, champion registry, or EX-182 changes are authorized by this diagnostic experiment. A later Macondo strength experiment would require a new preregistration and the authoritative ladder gates.

## Reproduction

Commands and exact seed ranges are intentionally pending: they will be added to the freeze and reservation artifacts after the seed-free feasibility gate. Do not collect target data until those artifacts exist and cross-hash this preregistration.
