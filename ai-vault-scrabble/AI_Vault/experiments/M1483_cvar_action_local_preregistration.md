# M1483: lower-tail CVaR action selection diagnostic (T04)

**Status: preregistered before execution; development-only; no official seeds.**

## Question and evidence

T04 in the discovery transfer library is an untested offline diagnostic:
compare expected-value (EV) and lower-tail CVaR action selection over empirical
payoff distributions at fixed alpha on independent held-out roots. M857/M631
reported an early conditional-tail screen but its confirmation was a runtime
failure on an old depth-2 court; this diagnostic tests the simpler fixed-alpha
CVaR rule on the current champion depth-1 court without changing the champion.

## Cohort and trial distributions

Use 48 fresh local NWL23/WESPA-double roots from GreedyAgent 3-ply prefixes
(local seeds `914803001-914803120`). Rank the equity top six root moves. For
each candidate, sample 64 independent opponent-rack worlds from the public
unseen multiset (separate deterministic stream per candidate and root) and
compute exact legacy depth-1 trial values:
`move.score - native_max_play_score(board_after, opponent_rack) + KLV2 leave`.
Trials 0-31 are selection samples; trials 32-63 are independent held-out
samples. No outcome fields are read for root selection.

## Arms (same selection samples, same final guard)

- EV: choose the candidate maximizing mean trial value over trials 0-31.
- CVaR25: choose the candidate maximizing lower-tail CVaR25 over trials 0-31
  (mean of the worst eight of 32 values; exact finite quantile).
- Both apply the existing champion score-sacrifice guard: if the chosen
  candidate's immediate score is below the equity-top score, use the equity-top
  candidate instead. Ties preserve lower equity rank.

## Endpoint and gate (development only)

Evaluate each policy's selected action on the independent 32 held-out trials:
paired mean legacy-value delta (CVaR25 minus EV), paired lower-tail CVaR25
delta, and action-change count. Primary endpoint for gate: paired held-out
CVaR25 delta; 20,000 root-cluster bootstrap resamples (seed 148300123). Gate
for considering a later native implementation/preflight: >=5/48 action
changes, held-out mean delta >=0 (not worsened), and held-out CVaR25 delta
>0 with 95% CI lower bound >0. Failure closes this fixed-alpha CVaR diagnostic
on this cohort without retuning, official seed reservation, engine/default
change, or strength claim.
