# M1485: phase-conditioned static-equity softmax reply local diagnostic

**Status: preregistered before execution; development-only; no official seeds.**

## Question and evidence

M632 confirmed a phase-conditioned opponent choice model (temperature 6 for
high bag, 4 for low bag) on Macondo action prediction, but M649's old depth-2
court integration was inconclusive with a negative point estimate (-52.9
spread, 5 seed clusters) and M1402's `level5_mix` depth-1 activation changed
only 1/20 actions. This diagnostic tests the M632 phase-conditioned stochastic
reply directly inside the current champion depth-1 legacy rollout on fresh
local roots, measuring activation, clock, and paired terminal-proxy value.

## Cohort and policy

- Fresh local NWL23/WESPA-double roots: 48 GreedyAgent 3-ply prefixes from
  local seeds `914805001-914805120` (no outcomes read for selection).
- Control action: default champion SearchAgent call (6x4, depth-1, equity
  pool, max-score reply, legacy utility, guard on, 2,000 ms cap).
- Candidate: same top-six equity roots and 6x4 budget, but each trial samples
  an opponent reply independently from the top-eight static-equity legal
  replies of the sampled opponent rack with softmax weights
  `exp((equity - max_equity) / T)`, where `T=6` if the public bag count after
  the root play is >=10 and `T=4` otherwise (M632 phase model). Trial value is
  `root.score - reply.score + root_leave` (the legacy formula; no other
  utility change), with the same score-sacrifice guard. The stochastic reply
  RNG is deterministic from root/candidate/trial seed.
- Candidate decision wall includes all top-k reply generations and sampling.

## Evaluation and gate (development only)

For each root, 4 paired physical worlds (world seeds `148520000 + root*4 + wi`)
apply control or candidate action and finish with the frozen M1378
static-equity continuation. Primary: paired terminal MP delta (candidate minus
control) with 20,000 root-cluster bootstrap resamples (seed 148500123);
secondary: spread delta, action changes, candidate decision wall. Gate for
considering a separate native implementation/preflight: >=5/48 action
changes, candidate p95 <=2,000 ms and max <=2,050 ms, MP delta >=+0.02 and
95% CI lower bound >0. Failure closes this phase-softmax depth-1 route on this
cohort without retuning, official seed reservation, engine/default change, or
strength claim.
