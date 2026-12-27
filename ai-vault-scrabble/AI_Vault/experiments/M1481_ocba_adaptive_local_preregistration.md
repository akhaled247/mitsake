# M1481: equal-work adaptive trial allocation (T01/OCBA-style) development diagnostic

**Status: preregistered before execution; development-only; no official seeds.**

## Question and evidence

The champion gives every root candidate four independent depth-1 trials. T01
(OCBA/ranking-and-selection) has not been tested after its non-replicating
fixed-trial neighbors (M1464/M1465/M-674). M1464 showed 4-trial action
instability, while pooled 6x16 failed external confirmation. This diagnostic
asks whether a simple equal-work adaptive stage allocation selects actions
with higher held-out depth-1 expected value than fixed 6x4 at the same 24-trial
budget.

## Root cohort and trial model

Generate 48 fresh local NWL23/WESPA-double roots from GreedyAgent 3-ply
prefixes using local seeds `914801001-914801120`. For each root, rank the
equity top six roots (`_rank_search_candidates`, candidates=6, pool="equity").
For each candidate and each of 64 independent sampled opponent-rack worlds
(separate deterministic `diagnostic_shared_trial_racks` stream per candidate),
compute the exact legacy depth-1 trial value
`move.score - native_max_play_score(board_after, opponent_rack) + KLV2 leave`.
Trials 0-23 are available to both policies; trials 24-63 form an independent
40-trial held-out value reference.

## Arms (equal 24-trial budget)

- Control (fixed 6x4): use trials 0-3 for each of six candidates; select the
  highest mean with the existing score-sacrifice guard and candidate-order
  tie breaking.
- Candidate (two-stage adaptive): give two trials to all six candidates
  (trials 0-1, 12 total); keep the top four means and give each two more
  (trials 2-3, total 20); keep the top two of those four and give each two more
  (trials 4-5, total 24); select the best final mean with the same guard and
  order tie breaking. Ties at each cut keep lower equity rank.

## Evaluation and gate (development only)

Primary: paired held-out 40-trial legacy value of candidate minus control per
root (20,000 root-cluster bootstrap resamples, seed 148100123). Secondary:
paired static-equity terminal-continuation MP delta on four shared physical
worlds per root (same continuation as M1478/M1480) and action-change count;
measure decision wall including trial evaluation. Gate for considering a
separate native implementation/preflight: >=8/48 action changes, primary mean
delta > 0 with 95% CI lower bound > 0, secondary terminal proxy MP mean
>= +0.02 with CI lower bound > 0, and max candidate decision wall <=2050 ms.
Failure closes this adaptive-allocation route on this fresh cohort without
retuning, official seed reservation, engine/default change, or strength
claim.
