# M1419 preregistration — equity-lead confidence floor for depth-1 overrides

## Question

The champion's 4-trial depth-1 search overrides the static-equity rank-one action when its sampled best mean exceeds the sampled equity-top mean by any positive amount, which can be noise. Does requiring a **+5.0 point** sampled-value lead (`equity_lead_floor=5.0`) over equity-top before overriding it improve match points against pinned Macondo Zig v1.0.8 SIU `go auto`?

## Basis and calibration

On 250 M1372 public SearchAgent views with the default 6-candidate x 4-trial court, 42/250 actions overrode equity-top; sampled lead gaps had median 11.25, first quartile ~4.26, and 11/42 were below 5.0 points. A 5.0-point floor is a conservative noise guard that removes only small-lead overrides. It is a fixed native option (`--search-equity-lead-floor`) and does not change trial count, candidate support, evaluation or clock. No M1372 outcomes are used; views are used only for this gap calibration.

## Arms and conditions

- Control: current champion defaults (Rust depth-1, 6 candidates x 4 trials, equity pool, max_score reply, legacy utility, exact endgame threshold 6, guard on, equity_lead_floor None, 2,000 ms actor clock, 20 ms reserve, cooperative movegen, 4 workers each).
- Candidate: identical plus `--search-equity-lead-floor 5.0`.
- Opponent: local pinned Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, local data/model.
- Smoke seed `20303565` (one seat-swapped cluster, two games/arm, blind integrity only). Main block `20303545-20303564` (20 fresh NWL23/WESPA clusters, 2 seat-swapped games/arm, 40 games/arm). Seeds reserved before run; main row INVOKED_RETIRED before first arm, CONSUMED only after both audits and summary succeed.

## Audits, analysis and gate

Prospective per-decision clock audit ceiling 2,100 ms; report raw maxima and counts above 2,000/2,050/2,100 ms. Both arms must pass independent outcome-excluding legality, deal and clock audits. Primary: paired seed-cluster match points candidate-minus-control; supporting W/D/L, mean paired spread delta, SearchAgent and Macondo game-total walls. 20,000 paired-cluster bootstrap resamples, seeds `14190101`/`14190102`. Advance to independent confirmation only if both audits pass, mean paired MP delta >= +0.02, and mean paired spread delta >0. No default/adoption change follows from this screen. No post-result tuning or seed reuse; restrict-data transfer forbidden.
