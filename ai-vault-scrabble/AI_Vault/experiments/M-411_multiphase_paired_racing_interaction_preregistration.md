# M-411 preregistration — multi-phase paired-racing interaction

## Rationale and hypothesis

M-386's paired-sequential selector beat independent uniform on 40 roots at bag counts 11–20. M-410 did not support transfer on five early roots at bag counts 70–74. These observations motivate, but do not establish, a phase interaction.

**H1:** at equal evaluation budgets, paired sequential has a larger holdout-regret advantage over independent uniform in late positions (bag 1–10) than in early positions (bag >=46), with middle positions (bag 21–45) reported as an ordered descriptive stratum. Primary interaction is per-game paired delta: `(paired-sequential regret − independent-uniform regret)_late − same_delta_early`. Negative favors the predicted phase interaction.

## Frozen public cohort and methods

- Use M-386 observation trace/audit, seeds `20266819–20266828` (ten games), one earliest eligible `search` position per seed in each fixed bag band: early >=46, middle 21–45, late 1–10. The prior M-386 roots are bag 11–20, so the late M-411 roots are different states. No substitutions; if any game lacks a root in a band, stop before evaluation.
- Validate the full M-386 M-310 audit, public unseen-tile accounting, and exact 12-candidate Rust/Python order/legality parity for all 30 selected roots. Do not use game results, panel scores/spreads, or hidden racks.
- Methods per root: independent uniform, paired uniform, paired sequential; exactly 96 depth-two diagnostic candidate-world evaluations each using the M-386 frozen schedule. Score each chosen candidate on 128 independently seeded shared holdout rack worlds. Discovery and holdout streams must be disjoint.
- Per-root cap 180s; total cap 1,800s. Append progress after every root. No retries or substitutions.

## Metrics and advancement rule

Primary statistic: mean of the ten within-game phase-interaction contrasts defined above. Compute a descriptive paired-game bootstrap 95% interval (10,000 resamples; seed `4110001`). Report mean/median regret per method and phase, all paired contrasts, exact evaluation counts, holdout matches, and elapsed time.

The phase-interaction mechanism is supported for follow-up only if the interaction mean is <= -2.0 regret points and its bootstrap upper endpoint is <0. This is not a strength gate. If either condition fails, do not design a bag-dependent policy from these data. Even if it passes, the result remains development evidence; require an independent public-position replication with held-out games before any online screen.

## Contamination and provenance limits

This reuses the already archived M-386 observation games for public-state diagnostics, so it is not independent confirmation of game strength. Selection is fixed by seed and bag band without game outcomes; late-band states are distinct from M-386's analyzed bag-11–20 roots. Freeze runner, M-410 selector/evaluator, native extension, trace/audit, lexicon and this preregistration before running. Persist candidate hashes, not move placements. Preserve M-380 and M-407 no-go decisions; no production defaults, champion or EX-182 changes.
