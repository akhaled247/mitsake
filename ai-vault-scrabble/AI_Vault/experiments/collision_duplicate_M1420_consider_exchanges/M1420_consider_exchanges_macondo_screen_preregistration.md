# M1420 preregistration — exchange consideration override screen vs Macondo go auto

## Question and mechanism

The champion never considers an exchange when at least one legal play exists. Does the existing opt-in `consider_exchanges=True` rule (compare every legal exchange's kept-tile leave value against the chosen play's static equity and exchange only when strictly higher) improve match points against pinned Macondo Zig v1.0.8 SIU `go auto`? This is a materially distinct action-family mechanism from recent evaluator/width/floor screens and is cheaply tested as configuration only.

## Arms, conditions, cohort

- Control: champion defaults (Rust depth-1, 6 candidates x 4 trials, equity pool, max_score reply, legacy utility, exact endgame threshold 6, guard on, consider_exchanges False, 2,000 ms clock, 20 ms reserve, cooperative movegen, 4 workers each).
- Candidate: identical plus `--search-consider-exchanges`.
- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, local data/model.
- Smoke seed `20303586`; main block `20303566-20303585` (20 fresh NWL23/WESPA clusters, 2 seat-swapped games/arm, 40 games/arm). Reserve before run; main row INVOKED_RETIRED before first arm, CONSUMED only after both audits+summary.

## Audits, analysis, gate

Prospective per-decision audit ceiling 2,100 ms; report maxima/counts >2,000/2,050/2,100 ms. Both arms must pass outcome-excluding legality, deal and clock audits. Primary paired seed-cluster match points candidate-minus-control; supporting W/D/L, mean paired spread delta, game-total times. 20,000 paired-cluster bootstrap resamples, seeds `14200101`/`14200102`. Advance to independent confirmation only if both audits pass, mean paired MP delta >= +0.02, and mean paired spread delta >0. No default/adoption change; no retune or seed reuse.
