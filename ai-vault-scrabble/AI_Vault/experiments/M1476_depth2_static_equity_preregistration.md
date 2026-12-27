# M1476: full depth-2 static-equity inner evaluation on the champion court

## Question and hypothesis

The champion ranks six static-equity root candidates and scores each with four
depth-1 rollouts using a max-score opponent reply and our KLV2 leave. M1471
tested the complete depth-2 6x4 spread policy using max-score inner reply and
counter selection (`depth2_inner_eval=score`) and failed its screen (-0.05 MP).
The existing opt-in full `depth2_inner_eval=static_equity` path instead selects
the opponent reply and own counter by static equity (score plus retained leave,
with opponent-rack horizon charge), aligning the two-ply model with the
static-equity value that Macondo's simming-style play uses. It has never had a
clean external verdict: earlier Macondo attempts (M-981/M-983/M-985) and the
local screen M-1013 terminated at integrity stops with no strength inference;
M-1018 tested only the narrower reply-only `static_equity_reply` mode and
failed activation; M1471 tested `score` inner evaluation only.

M1476 asks whether the full depth-2 6x4 spread policy with
`depth2_inner_eval=static_equity` improves match points against pinned Macondo
Zig v1.0.8 `go auto` over the unchanged depth-1 champion under the same
2,000 ms actor clock. No engine source change is required; the option already
exists in the frozen native/Python engine.

## Mechanism and scope

Candidate changes only the rollout depth (1 to 2), its inner decision cap
(2,500 to 1,800 ms), and `depth2_inner_eval` (`score` to `static_equity`):
same six static-equity candidate roots, four independent trials per root,
`equity` candidate pool, `max_score` root reply, `legacy` rollout utility,
spread objective, exact endgame threshold 6, score-sacrifice guard on,
uniform opponent-rack sampling, two workers/threads declared equally, 2,000 ms
total decision deadline with 20 ms reserve, and cooperative movegen deadline.
The candidate is the intact two-ply static-equity package, not a retune of a
single root support or stop rule. Exploratory outcome-blind local probe on 20
fresh Greedy-prefix states changed 5/20 actions; candidate wall mean/p95/max
260.8/388.9/491.2 ms with zero decisions over 2,000 ms, all moves legal. These
probes are development evidence only and do not enter any strength estimate.

## Outcome-blind development preflight

Before reserving any official match seed, run
`mitsake/scripts/m1476_depth2_static_equity_preflight.py` ->
`M1476_development_preflight.json` on fresh local Greedy-prefix states seeded
`914797101-914797200` (warmup seed `914797100`, discarded). Capture the first
state after three Greedy plies from each game until 60 states are collected.
Evaluate each state with fresh control (champion depth-1) and candidate
(depth-2 static-equity) agents using the same game seed, alternating arm
order; every returned move must apply legally with tile invariants intact. No
game outcome, terminal score, hidden rack, or hidden bag order is read or
compared. Hard gate (pass before reserving official seeds): 60 states captured,
at least 12/60 actions differ from control, all moves legal, and zero candidate
decision walls over 2,100 ms. Record per-state walls, >2,000/2,050/2,100 counts,
and degeneracy/fallback diagnostics. If the gate fails, M1476 stops without
reserving official seeds.

## Arms, seeds, and conditions

- Control: current champion defaults (Rust depth-1, six candidates x four
  independent trials, `equity` candidate pool, `max_score` reply, `legacy`
  rollout utility, exact endgame threshold 6, score-sacrifice guard on,
  bagless horizon off, cooperative movegen deadline, 2,000 ms actor clock with
  20 ms reserve, four workers each, uniform opponent rack model, no
  immediate-rackout override).
- Candidate: identical configuration except `rollout_depth=2`,
  `rollout_depth_ms_cap=1800.0`, and `depth2_inner_eval=static_equity` (full
  opponent-reply and own-counter static-equity selection plus opponent-rack
  horizon charge); all other champion settings unchanged.
- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, four
  workers each, pinned local data/model/runner. All source/asset hashes are
  captured by the freeze.
- Smoke seed `20304556`: one fresh seat-swapped cluster, two games per arm,
  blind legality/deal/config/KLV2/clock audit only.
- Main block `20304456-20304555`: 100 fresh NWL23/WESPA seat-swapped clusters,
  200 games per arm (400 total), same block both arms, no interim outcome
  inspection. Both rows are reserved only after the preflight gate passes;
  smoke row becomes `INVOKED_RETIRED` before first smoke arm; main row remains
  `RESERVED_NOT_INVOKED` until smoke audits pass, then becomes
  `INVOKED_RETIRED` before first main arm and `CONSUMED` only after both arms,
  both blind audits and paired summary succeed. Failed/aborted arms stay
  `INVOKED_RETIRED`; no seed reuse.

## Audits, endpoints, power, and gate

Prospective 2,100 ms per-decision audit ceiling. Both arms must pass independent
outcome-excluding legality, deal-parity, configuration (including rollout depth
1/2, inner mode `score`/`static_equity`, rollout caps 2,500/1,800 ms, same
6x4 equity roots, max-score root reply, legacy utility, uniform sampling,
KLV2 loaded/hash and all frozen champion clock/endgame fields), and clock
audits before outcome analysis. Analyze only after both main audits pass.
Report W/D/L, paired cluster match-point delta and 95% CI (20,000 bootstrap
resamples, seed 14760101), mean paired spread delta and 95% CI (seed 14760102),
game-total times, decision maxima/buckets, depth-2 cap/fallback diagnostics,
and action-difference statistics.

Power disclosure: recent Macondo cluster panels imply paired-cluster MP SD
roughly 0.26-0.41 MP. With 100 independent clusters the prospective two-sided
95% CI-lower>0 gate has about 80% power for a true MP effect near +0.075 to
+0.115 (about +0.08 MP at SD ~0.30), not for tiny +0.03 effects. M1476 is
therefore a test of a moderate-to-large effect; failure closes this package on
these seeds without retuning, while acknowledging smaller effects are not
excluded.

Gate (single-stage; no prior 20-cluster screen): both audits pass, mean paired
MP delta >= +0.03, 95% CI lower bound > 0, and mean paired spread delta > 0.
A pass is a prospective confirmation-grade result for the opt-in route and may
warrant a separate adoption/promotion decision, but does not itself change any
champion default. No default change is authorized without the existing
adoption gate. Failure or inconclusive result closes this package on these
seeds without retuning.

## Integrity

No outcome or hidden-state field is used for action selection, preflight,
exposure, or analysis before both audits pass. All source/runtime/lexicon/
KLV2/Macondo hashes are frozen explicitly before smoke, including the
compiled native extension, M1476 preflight script/output, preregistration and
panel tools. No unrelated concurrent writer files are modified or reverted.
No M1475 or other retired/consumed seeds are reused.
