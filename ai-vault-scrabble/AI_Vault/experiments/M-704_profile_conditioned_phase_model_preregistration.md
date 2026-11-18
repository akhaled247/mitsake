# M704 preregistration: profile-conditioned phase action models

**Date:** 2026-11-17. **Primary family:** Data, opponent characterization, and empirical behavioral models (streak 1 after switching from Evaluation streak 2). **Class:** action-prediction study; no strategic-strength claim.

## Hypothesis

M632's phase map (T6 for public bag count >=10, T4 below 10) improved pooled Macondo action likelihood, but M696's qualified cross-profile evaluation found sharply different gains: HASTY -0.5023 and SIMMING +0.2686 nats/play. A single phase-temperature map may conceal stable within-profile differences.

Treatment: fit a two-phase temperature map independently for HASTY and SIMMING from development games, using the M632 candidate grid `{2,3,4,6,8}`. Control: fit one shared two-phase map to both profiles, weighting each profile equally and each game equally within profile. The only model difference is whether the temperature map can depend on the pinned Macondo profile. This tests action prediction, not whether using the model improves Mitsake's moves.

## Data blocks and exact policy

Use pinned Macondo v0.13.9+NWL23.kwg+cgp-bot. Collect complete games with the EX043 search control frozen to M696 settings: 8 trials, 12 candidates, depth-2, 1,200ms cap, `equity_score_union`, `max_score`, legacy rollout utility, native warm-up; Mitsake alternates seats across 20 games/profile. Collect the acting Macondo rack only for offline legal-action replay and likelihood scoring. No hidden rack labels enter state selection or model fitting before game completion/integrity checks.

- Development: HASTY seeds **20296458-20296477**; SIMMING **20296478-20296497**.
- Conditional independent confirmation: HASTY **20296498-20296517**; SIMMING **20296518-20296537**, only if the frozen development coverage and model-separation gates pass.
- Each game seed used once, no replacements or pooling. Stop and retire the launched block on timeout, helper failure, incomplete game, source mismatch, tile/rack leak, or integrity failure. Total wall cap 3,600 seconds per stage.
- A choice row is an eligible legal Macondo play. Exchanges are excluded from likelihood but retained in replay/integrity. Terminal settlement points are not treated as the played word score.
- Split by game, never by turn. HASTY and SIMMING development games are separate from their confirmation games.

## Frozen model selection

For each legal action, compute the existing static equity; for chosen action `a`, score `log P(a)=equity(a)/T - logsumexp_j(equity(j)/T)`. Phase is `bag_count_before >= 10` or `<10`. This uses the existing M632 scorer and action replay, with a new profile-aware fitting/analyzer. Candidate maps range over `{2,3,4,6,8}²`.

Fit the shared control by maximizing the equal-profile average of equal-game mean log likelihood on development games. Fit each profile map by maximizing that profile's equal-game mean. Deterministic ties prefer the map minimizing `abs(log(T_high/4))+abs(log(T_low/4))`, then ascending `(T_high,T_low)`. A phase temperature is fitted only with >=30 eligible plays from >=10 development games in that profile/phase; otherwise freeze that phase to the shared-map temperature. If either profile lacks 200 development plays or either phase in either profile lacks its support floor, stop before confirmation as infeasible. The profile maps must differ from the shared map in at least one supported phase for at least one profile; otherwise do not collect confirmation, since the treatment collapses to the control.

No training-time action results are exposed until the full development block passes integrity. Do not inspect confirmation outcomes until the model maps, development scores, and hashes are frozen. No online adaptation, Bayesian type inference, rack-posterior changes, feature changes, or probability calibration is part of M704.

## Metrics and gates

Primary confirmation endpoint: treatment-minus-control equal-game mean log likelihood in nats/eligible play, first averaged within game, then within each profile, then equally across HASTY and SIMMING. Bootstrap games independently within each profile, 20,000 replicates, PCG64 seed 70420261117; report a stratified 95% interval and both profile-specific means/intervals.

Advancement requires all of:

1. 20 complete terminal games/profile and replay/tile/rack integrity pass;
2. >=200 eligible plays from >=15 games/profile, plus >=50 plays from >=10 games in each bag phase/profile;
3. at least one profile's selected map differs from the shared map in a supported phase;
4. equal-profile primary gain >= **+0.02 nats/play** and bootstrap 95% lower endpoint >0;
5. each profile-specific point estimate is >= **-0.02 nats/play** (no meaningful profile harm).

If the 95% upper endpoint is <=0 with integrity/support passing, classify evidence against this profile-conditioned temperature mechanism. Other misses are inconclusive or infeasible. No retuning, pooling, replacement, or refit on confirmation. A pass supports only predictive heterogeneity in these two pinned configurations; any move-selection or match-strength test needs a new preregistration and fresh data.

## Correctness, provenance, and privacy

Before collection, freeze the collector, M632 scorer hash, action-model fit/scorer, EX043 command/configuration, Macondo helper/opponent/ONNX binaries, NWL23 lexicon, native extension, Python interpreter, seeds, bootstrap, and runtime. Assert the exact `mitsake/.venv/Scripts/python.exe`, native exports used by the current helper, and Macondo identity. Require one legal replay per observed move, rack/tile conservation, 0 rack leaks from search agent telemetry, exact seed/seat balance, all terminal games, and hash-matched artifacts. Capture process output to files; do not stream arm outcomes to chat or stdout before full block integrity is checked.

No source code from Macondo or papers is copied. M632's Richards-Amir reference and its TWL06/older-Quackle setting motivate action-likelihood modeling only. M696's after-collection scorer corrections qualify its profile divergence; M704 uses fresh games and freezes the scorer before collection. No production/default/champion/EX-182 or official rung changes are authorized by this experiment.

## Current status

Preregistered before M704 code changes or source seed reservation. Next step is to adapt the M696 runner/scorer into write-once M704 stages, add tests for profile split, phase support, tie-breaking and equal-profile weighting, then freeze and validate seeds. No M704 seed is reserved yet; next fresh Macondo seed is **20296458**.
