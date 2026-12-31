# M1475: bagless-horizon endgame search on the champion court

## Question and hypothesis

The champion follows six equity-ranked depth-1 6x4 rollouts until only seven
or fewer total rack tiles remain with an empty bag, where it switches to the
bounded exact endgame solver. M807 showed that a common-depth alpha-beta
search with greedy leaf completion is locally feasible on bag-empty positions
with 7-14 total rack tiles, completing common depths 1-6 within a 6,000 ms
budget; M808-M810 integrated that opt-in evaluator into `SearchAgent` and the
Macondo panel entrypoint, but it was frozen to the older 12-candidate depth-2
court and has never had a competitive-strength test.

M1475 asks whether invoking the existing bagless-horizon endgame evaluator on
the **unchanged champion court** at bag-empty positions with 7-14 total rack
tiles improves match points against pinned Macondo Zig v1.0.8 `go auto` under
the same 2,000 ms actor clock. This is a structural endgame mechanism, not a
candidate-width, trial-budget, sampling, or utility retune.

## Mechanism and scoping

The existing native evaluator (`evaluate_bounded_peg_endgame_root_candidates_broad_screen`,
one worker) receives the public bag-empty state, reconstructs the opponent
rack from public tile conservation, and searches a frozen root candidate set:
the champion's top six equity plays plus the legal pass action. It screens all
root candidates at a common shallow depth, deepens the best four up to depth
six, returns only the selected action from the last fully completed common
horizon, and falls back to the top-ranked play if no depth completes. All work
is bounded by the remaining 2,000 ms decision budget minus the 20 ms reserve;
the existing bounded exact solver remains first priority for bag-empty states
with total rack tiles <= 6. No candidate-scoring, rollout, sampling, opponent,
or default configuration changes.

M1475 scopes the `bagless_horizon_endgame` constructor guard to allow either
the original frozen 12/24-candidate depth-2 court or the champion 6x4
depth-1 equity court with `rollout_depth_ms_cap=2500`, total deadline 2,000 ms,
reserve 20 ms, `max_score` reply, `legacy` utility and uniform opponent rack.
Focused tests cover the champion guard, rejection of near-miss configurations,
remaining-budget forwarding, legal fallback, exact-endgame priority, and
native bridge action validity. Exploratory outcome-blind local probes on 16
fresh Greedy-generated bag-empty positions were used only for feasibility
(11/16 candidate actions differed from control; candidate wall
1,978.8-1,982.7 ms, zero >2,000 ms; single- vs four-worker probes gave the
same action on 6/6 states, so one worker is retained). These probes are not
official seeds and do not enter any strength estimate.

## Outcome-blind development preflight

Before reserving any official match seed, run
`mitsake/scripts/m1475_bagless_horizon_preflight.py` -> 
`M1475_development_preflight.json` on fresh local games seeded
`914795101-914795200` (plus warmup `914795100`, never timed or analyzed).
Keep the first bag-empty public state from each game with 7-14 total rack
tiles, stopping at 60 captured states. Each state is evaluated by fresh
control (champion defaults) and candidate (`bagless_horizon_endgame=True`,
one worker) agents using the same game seed; arms are alternated in order and
every returned move must apply legally with tile invariants intact. No game
outcome, terminal score, or hidden rack field beyond the public state is read
or compared. Hard feasibility gate (must pass before reserving official
seeds): 60 states captured, at least 15/60 eligible-state actions differ from
control, all moves legal with tile invariants, and zero candidate decision
walls over 2,100 ms. Per-state wall times, >2,000/2,050/2,100 counts,
completed depths, fallbacks, and deadline-overrun values are recorded. If the
gate fails, M1475 stops without reserving official seeds.

## Arms, seeds, and conditions

- Control: current champion defaults including the committed foundation
  integrity baseline and M1473 Pareto clock repair: Rust depth-1, six
  candidates x four independent trials, `equity` candidate pool,
  `max_score` reply, `legacy` rollout utility, exact endgame threshold 6,
  score-sacrifice guard on, bagless horizon off, cooperative movegen
  deadline, 2,000 ms actor clock with 20 ms reserve, four workers each,
  uniform opponent rack model, no immediate-rackout override.
- Candidate: identical configuration except
  `--search-bagless-horizon-endgame --search-bagless-horizon-workers 1`
  (active only at bag-empty positions with total rack tiles 7-14).
- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, four
  workers each, pinned local data/model/runner. All source/asset hashes are
  captured by the freeze.
- Smoke seed `20304455`: one fresh seat-swapped cluster, two games per arm,
  blind legality/deal/config/KLV2/clock audit only.
- Main block `20304395-20304454`: 60 fresh NWL23/WESPA seat-swapped clusters,
  120 games per arm (240 total), same block both arms, no interim outcome
  inspection. Both rows are reserved only after the preflight gate passes;
  smoke row becomes `INVOKED_RETIRED` before first smoke arm; main row remains
  `RESERVED_NOT_INVOKED` until smoke audits pass, then becomes
  `INVOKED_RETIRED` before first main arm and `CONSUMED` only after both arms,
  both blind audits and paired summary succeed. Failed/aborted arms stay
  `INVOKED_RETIRED`; no seed reuse.

## Audits, endpoints, power, and gate

Prospective 2,100 ms per-decision audit ceiling. Both arms must pass independent
outcome-excluding legality, deal-parity, configuration (including
`search_bagless_horizon_endgame` false control / true candidate,
`search_bagless_horizon_workers=1` both, candidate pool `equity` both, and all
frozen champion clock/endgame fields), and clock audits before outcome
analysis. Analyze only after both main audits pass. Report W/D/L, paired
cluster match-point delta and 95% CI (20,000 bootstrap resamples, seed
14750101), mean paired spread delta and 95% CI (seed 14750102), game-total
times, decision maxima/buckets, bagless-horizon call/depth/fallback counts,
and action-difference statistics.

Power disclosure: recent Macondo cluster panels imply paired-cluster MP SD
roughly 0.26-0.41 MP. With 60 independent clusters the prospective two-sided
95% CI-lower>0 gate has about 80% power only for a true MP effect near +0.09
to +0.15 MP (about +0.10 MP at SD ~0.30), not for small +0.03-0.05 effects.
M1475 is therefore a decisive test of a large endgame effect; an inconclusive
or negative result closes this route on these seeds without retuning, while
acknowledging that smaller true effects are not excluded.

Emergency/decisive gate (single-stage; no prior 20-cluster screen): both
audits pass, mean paired MP delta >= +0.03, 95% CI lower bound > 0, and mean
paired spread delta > 0. A pass is a prospective confirmation-grade result for
the opt-in route and may warrant a separate adoption/promotion decision, but
does not itself change any champion default. No default change is authorized
without the existing adoption gate. Failure or inconclusive result closes
this bagless-horizon route on these seeds without retuning.

## Integrity

No outcome or hidden-state field is used for action selection, preflight,
exposure, or analysis before both audits pass. All source/runtime/lexicon/
KLV2/Macondo hashes are frozen explicitly before smoke, including the
compiled native extension, M1475 preflight script/output, preregistration and
panel tools. No unrelated concurrent writer files are modified or reverted.
No M1474 or other retired/consumed seeds are reused.
