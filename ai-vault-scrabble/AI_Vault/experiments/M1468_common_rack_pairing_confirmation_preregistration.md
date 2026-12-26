# M1468: independent confirmation of common-rack paired trial sampling (retry after infrastructure stop)

## Question and hypothesis

M1466 registered a fresh 20-cluster Macondo screen of sharing the same sampled
opponent-rack worlds across all six root candidates (`pair_trial_samples=True`,
6 candidates x 4 trials, depth 1) versus the unchanged champion independent
sampler. Both arms passed blind audits and source freeze verification; the
candidate scored W-D-L 21-1-18 versus control 17-0-23, paired match-point delta
**+0.1125** (95% CI [-0.0625, +0.3000]), mean paired spread delta **+21.700**
(95% CI [-9.475, +52.525]), with Search max decision 1,086.417 ms candidate /
1,989.466 ms control and zero >2,100 ms. The screen gate passed
(MP delta >= +0.02 and spread delta > 0), but the confidence interval crosses
zero and the M1466 preregistration requires a fresh independent confirmation
before any adoption consideration.

M1467 was the first independent confirmation attempt on fresh seeds
20304127-20304186. Its freeze verified and smoke passed, and control completed
120 games, but candidate main stopped at game index 83 / seed 20304168 with
`TimeoutError: timed out waiting for SIU engine`. No paired summary or gate
analysis was produced; M1467 is closed as infrastructure failure and its seed
block and outputs are excluded. M1467 revealed no strength information.

M1468 repeats the identical confirmation arms, configuration, opponent, and
prospective gate on another fresh seed block. It is not a new mechanism or a
retune. No M1466 or M1467 cluster/action/outcome enters this confirmation.

## Arms and conditions

- Control: current champion defaults exactly as M1466/M1467 (Rust depth-1, six
  candidates x four independent trials, pair_trial_samples=false, equity
  candidate pool, max_score reply evaluation, legacy rollout utility, exact
  endgame threshold 6, score-sacrifice guard on, cooperative movegen deadline,
  2,000 ms actor clock, 20 ms reserve, four workers each, uniform opponent rack
  model, no immediate-rackout override).
- Candidate: identical configuration except `--search-pair-trial-samples`
  (common sampled opponent-rack worlds across all six root candidates at the
  same six candidates x four trials).
- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, four
  workers each, pinned local data/model/runner.
- Smoke seed `20304248`: one fresh seat-swapped cluster, two games per arm,
  blind legality/deal/config/clock audit only.
- Main block `20304188-20304247`: 60 fresh NWL23/WESPA seat-swapped clusters,
  120 games per arm (240 total). Same block both arms; no interim outcome
  inspection. Reserve both rows before invocation; smoke retired after audits;
  main row `INVOKED_RETIRED` before control and `CONSUMED` only after both
  arms, both blind audits, and paired summary succeed.

## Audits, endpoints, and gate

Prospective 2,100 ms per-decision audit ceiling. Both arms must pass independent
outcome-excluding legality, deal-parity, configuration (including
`search_pair_trial_samples` false control vs true candidate, `trials=4` both,
legacy rollout utility, max_score reply, champion defaults/KLV2 loaded/hash),
and clock audits before outcome analysis. Report W/D/L, paired cluster MP delta
and 95% CI (20,000 bootstrap resamples seed 14680101), mean paired spread delta
and CI (seed 14680102), game-total times, decision maxima/buckets, and
action-difference statistics.

Confirmation gate (from M1466 prereg, unchanged): both audits pass, mean paired
MP delta >= +0.03, 95% CI lower bound > 0, and mean paired spread delta > 0.
This confirmation alone does not authorize a champion default change; any
promotion must separately satisfy the existing adoption/promotion gate. Failure
or inconclusive result closes this common-rack paired-sampling route on these
seeds without retuning.

## Integrity

No outcome or hidden-state field is used for action selection or preflight. All
source/runtime/lexicon/KLV2/Macondo hashes are frozen explicitly before smoke,
including the compiled native extension. No unrelated concurrent writer files
are modified or reverted. No M1466 or M1467 seeds/outputs are reused or
reanalyzed here.
