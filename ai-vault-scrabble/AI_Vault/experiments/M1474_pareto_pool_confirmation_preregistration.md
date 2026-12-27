# M1474: independent confirmation of Pareto score/leave/exposure candidate pool after exact front-peeling clock repair

## Question and hypothesis

M1473 screened the existing opt-in candidate pool
`pareto_score_leave_exposure` against the champion `equity` pool after the
exact front-peeling clock repair (commit `d3f20b49`). Both 40-game arms passed
blind audits and source-freeze verification; control scored W-D-L 17-1-22 and
candidate 19-1-20, paired match-point delta **+0.0500** (95% CI
[-0.1000, +0.2000]), mean paired spread delta **+19.600** (95% CI
[-18.550, +56.700]). Search decision maxima were 1,989.431 ms control and
752.803 ms candidate, with zero decisions over 2,000 ms in either arm. The
registered screen gate passed (MP delta >= +0.02 and spread delta > 0), but the
confidence interval crosses zero and the M1473 preregistration requires a fresh
independent confirmation before any adoption consideration.

M1474 repeats the identical candidate-pool and champion arms, opponent,
configuration, and prospective gate on a fresh seed block. It is not a new
mechanism or a retune. No M1473 outcome, action or cluster enters this
confirmation.

## Arms and conditions

- Control: current champion defaults exactly as M1473 (Rust depth-1, six
  candidates x four independent trials, `equity` candidate pool, `max_score`
  reply evaluation, `legacy` rollout utility, exact endgame threshold 6,
  score-sacrifice guard on, cooperative movegen deadline, 2,000 ms actor clock,
  20 ms reserve, four workers each, uniform opponent rack model, no
  immediate-rackout override), with the committed exact Pareto front-peeling
  clock repair.
- Candidate: identical configuration except
  `--search-candidate-pool pareto_score_leave_exposure` (same six-candidate
  request, same depth-1 6x4 legacy rollout and all other settings).
- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, four
  workers each, pinned local data/model/runner. Explicit executable, data path,
  KLV2 hash and asset files are captured by the source freeze.
- Smoke seed `20304394`: one fresh seat-swapped cluster, two games per arm,
  blind legality/deal/config/KLV2/clock audit only.
- Main block `20304334-20304393`: 60 fresh NWL23/WESPA seat-swapped clusters,
  120 games per arm (240 total). Same block both arms; no interim outcome
  inspection. Reserve both rows before freeze/invocation; smoke row becomes
  `INVOKED_RETIRED` before first smoke arm; main row remains
  `RESERVED_NOT_INVOKED` until smoke audits pass, then becomes
  `INVOKED_RETIRED` before first main arm and `CONSUMED` only after both arms,
  both blind audits and paired summary succeed. Failed/aborted arms stay
  `INVOKED_RETIRED`; no seed reuse.

## Audits, endpoints, and gate

Prospective 2,100 ms per-decision audit ceiling. Both arms must pass independent
outcome-excluding legality, deal-parity, configuration (including candidates 6
and trials 4 both, depth 1 both, rollout cap 2500 both, candidate pool equity
control vs pareto_score_leave_exposure candidate, legacy utility, max_score
reply, paired sampling off, champion defaults, KLV2 loaded/hash and all frozen
clock/endgame fields), and clock audits before outcome analysis. Analyze only
after both main audits pass. Report W/D/L, paired cluster match-point delta and
95% CI (20,000 bootstrap resamples, seed 14740101), mean paired spread delta and
95% CI (seed 14740102), game-total times, decision maxima/buckets, and
action-difference statistics.

Confirmation gate (from M1473 prereg, unchanged): both audits pass, mean paired
MP delta >= +0.03, 95% CI lower bound > 0, and mean paired spread delta > 0.
This confirmation alone does not authorize a champion default change; any
promotion must separately satisfy the existing adoption/promotion gate. Failure
or inconclusive result closes this Pareto candidate-pool route on these seeds
without retuning.

## Integrity

No outcome or hidden-state field is used for action selection. Development
clock feasibility for the identical implementation was already established by
`M1473_development_diagnostic.json` and `M1473_development_preflight.json`;
M1474 changes no engine, tool, clock or opponent behavior. All
source/runtime/lexicon/KLV2/Macondo hashes are frozen explicitly before smoke,
including the compiled native extension and M1474 preregistration/tool. No
unrelated concurrent writer files are modified or reverted. No M1473 or other
retired/consumed seeds are reused or reanalyzed here.
