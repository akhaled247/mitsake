# M1466: common-rack paired trial sampling Macondo screen

## Question and hypothesis

The champion's depth-1 search evaluates six equity root candidates with four
independent opponent-rack samples each. M1465 tested simply increasing trials
to 16 on the same independent sampler and failed its Macondo screen
(candidate 16-0-24 vs control 17-1-22; paired MP delta -0.0375, 95% CI
[-0.2375, +0.1625]). M1466 instead asks whether sharing the same four sampled
opponent racks across all six root candidates (common random numbers / paired
trial sampling, `pair_trial_samples=True`) reduces candidate-comparison noise
at equal trial count and equal or lower wall time, improving fresh-seed match
points against pinned Macondo.

The mechanism is materially different from closed routes: it does not add
rollouts (M1465), widen candidates (M1418), alter utility/leave (M1451/M1460),
canonicalize unseen order (M1463), or change endgame evaluation (M1414/M1416).
It couples all root evaluations to one common set of opponent-rack worlds so
root scores are compared on identical draws instead of independent noise.

Prior decision-level diagnostics (not terminal strength evidence): M1282 found
independent 4-trial depth-1 selection regret 2.536 points versus a 32-world
reference; M1283 found actual paired-minus-independent regret reduction +0.736
points (cluster bootstrap 95% CI [-0.085, +1.588]) and 43.8% action changes at
equal 6x4 work (mean 67.9 vs 54.0 ms); M1269 found +0.344 points/decision
(CI [-0.086,+0.839]) and 20.94% action changes. Those intervals cross zero and
were development-only; no Macondo terminal panel previously tested paired
sampling at the current 6x4 champion court.

## Arms and conditions

- Control: current champion defaults (Rust depth-1, six candidates x four
  independent trials, pair_trial_samples=false, equity candidate pool,
  max_score reply evaluation, legacy rollout utility, exact endgame threshold
  6, score-sacrifice guard on, cooperative movegen deadline, 2,000 ms actor
  clock, 20 ms reserve, four workers each, uniform opponent rack model, no
  immediate-rackout override).
- Candidate: identical configuration and execution path except
  `--search-pair-trial-samples` (shared sampled opponent-rack worlds across
  the six root candidates at the same six candidates x four trials).
- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, four
  workers each, pinned local data/model/runner.
- Smoke seed `20304126`: one fresh seat-swapped cluster, two games per arm,
  blind legality/deal/config/clock audit only.
- Main block `20304106-20304125`: 20 fresh NWL23/WESPA seat-swapped clusters,
  40 games per arm (80 total). Same block both arms; no interim outcome
  inspection. Reserve both rows before invocation; smoke retired after audits;
  main row `INVOKED_RETIRED` before control and `CONSUMED` only after both
  arms, both blind audits, and paired summary succeed.

## Outcome-blind development preflight

M1466 preflight on 60 fresh local Greedy-prefix public states (canonical sorted
unseen order, same agent seed per arm): shared-rack paired sampling changed
the action vs independent sampling on 12/60 games; deterministic repeats
matched 60/60 for both arms; candidate decision mean/p95/max
77.45/169.01/241.98 ms with zero over 2,000 ms (control mean/p95/max
114.49/219.23/1,489.01 ms). No outcome or hidden-state field was read.
Evidence: `M1466_development_preflight.json`.

## Audits, endpoints, and gates

Prospective 2,100 ms per-decision audit ceiling. Both arms must pass independent
outcome-excluding legality, deal-parity, configuration (including
`search_pair_trial_samples` false control vs true candidate, `trials=4` both,
legacy rollout utility, max_score reply, champion defaults/KLV2 loaded/hash),
and clock audits before outcome analysis. Report W/D/L, paired cluster MP delta
and 95% CI (20,000 bootstrap resamples seed 14660101), mean paired spread delta
and CI (seed 14660102), game-total times, decision maxima/buckets, and
action-difference statistics.

Screen gate (advance to independent confirmation only): both audits pass, mean
paired MP delta >= +0.02, and mean paired spread delta > 0. No adoption or
champion-default change is authorized by this screen. Any screen pass requires
a fresh independent confirmation on new seeds (60 clusters / 120 games per arm)
with prospective gate: both audits pass, mean paired MP delta >= +0.03, 95% CI
lower bound > 0, mean paired spread delta > 0; champion adoption still requires
the existing separate adoption/promotion gate. A failed or inconclusive screen
closes this common-rack paired-sampling route on these seeds without retuning.

## Integrity

No outcome or hidden-state field is used for action selection or preflight. All
source/runtime/lexicon/KLV2/Macondo hashes are frozen explicitly before smoke,
including the compiled native extension. No unrelated concurrent writer files
are modified or reverted.
