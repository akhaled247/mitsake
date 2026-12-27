# M1473: Pareto score/leave/exposure candidate-pool screen after exact front-peeling clock repair

## Question and hypothesis

The champion builds its six-candidate support purely from static equity
(`score + KLV2(leave)`), ignoring the handcrafted board-exposure term when KLV2
is loaded. The existing opt-in candidate pool `pareto_score_leave_exposure`
admits Pareto-nondominated score/leave/exposure moves into the root support and
runs the unchanged depth-1 6x4 legacy rollout. This asks whether exposure-aware
Pareto candidate admission improves fresh-seed match points against pinned
Macondo Zig v1.0.8 `go auto` under the same 2,000 ms actor clock.

M1472 attempted this same hypothesis but closed as an **integrity stop**
without strength inference: the candidate arm's blind audit failed at games
28/29 under the 2,100 ms ceiling, with three candidate decisions at
2,951.25 ms, 11,480.40 ms and 3,750.40 ms. M1473 is a fresh-seed retest of the
unchanged candidate-pool definition after repairing that clock defect.

## Development evidence and clock repair

Replaying the archived M1472 public views in the live engine identified the
cause as root candidate-support computation, not Macondo or a strategic effect:
the old `pareto_score_leave_exposure` implementation materialized an O(n^2)
dominance graph over all unique legal plays (32,951 unique plays on the worst
recorded state). Observed on the recorded M1472 candidate turns: 2,951 ms /
11,480 ms / 3,750 ms before the fix, versus 417 ms for the equity pool on the
same board; after the fix the same states are below 1 s in the recorded
development diagnostic. No outcome fields were inspected for this diagnosis.

The fix preserves the existing pool's exact support and ordering semantics:

- root Pareto support is selected by peeling nondominated fronts directly from
  the remaining plays (no full O(n^2) dominance graph); it is verified against
  the old brute-force dominance-graph reference across widths and input
  rotations, ties, and multi-front cases;
- the legacy search root-support path passes the remaining decision deadline;
  if support selection reaches the deadline it returns the existing
  equity/score control support (legal, deterministic candidates), so root
  support cannot run unboundedly past the actor clock;
- Python and native front-peeling implementations are kept in parity, with
  native/Python support-order tests added.

The pool's candidate-support target remains the existing M744 definition: the
deduplicated union of the top-`candidates` plays by equity and the
top-`candidates` plays by score, with Pareto front peeling selecting up to that
union width. The only behavior change is exact front-peeling equivalence and
deadline fallback; no candidate-pool objective, scoring, utility, reply policy,
clock, or default was changed.

### Outcome-blind development preflight

Before reserving official seeds, run `m1473_pareto_pool_preflight.py` on 60
fresh local Greedy-prefix public states (development-only local seeds
`914793101-914793160`, not official ledger seeds). It compares the champion
equity pool and `pareto_score_leave_exposure` with the same SearchAgent
configuration used by the panel, reading no outcomes. Record per-arm decision
wall times, over-1800/2000/2100 counts, and action-change count in
`M1473_development_preflight.json`. Hard feasibility gate before smoke: zero
candidate decisions over 2,100 ms and at least one action change. Preflight
failure stops M1473 before any official seed invocation.

## Arms and conditions

- Control: current default champion configuration, including the committed
  foundation-integrity correctness baseline and the M1473 Pareto front-peeling
  repair, otherwise unchanged: Rust depth-1, six candidates x four independent
  trials, `equity` candidate pool, `max_score` reply evaluation, `legacy`
  rollout utility, exact endgame threshold 6, score-sacrifice guard on,
  cooperative movegen deadline, 2,000 ms actor clock with 20 ms reserve, four
  workers each, uniform opponent rack model, no immediate-rackout override.
- Candidate: identical configuration except
  `--search-candidate-pool pareto_score_leave_exposure` (same six-candidate
  request, same depth-1 6x4 legacy rollout and all other settings).
- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, four
  workers each, pinned local data/model/runner. Explicit executable, data path,
  KLV2 hash and asset files are captured by the source freeze.
- Smoke seed `20304333`: one fresh seat-swapped cluster, two games per arm
  (total two games per arm, one per seat), blind legality/deal/config/KLV2/clock
  audit only.
- Main block `20304313-20304332`: 20 fresh NWL23/WESPA seat-swapped clusters,
  40 games per arm (80 total). Same block both arms; no interim outcome
  inspection. Reserve both rows before freeze/invocation; smoke row becomes
  `INVOKED_RETIRED` before first smoke arm; main row remains
  `RESERVED_NOT_INVOKED` until smoke audits pass, then becomes
  `INVOKED_RETIRED` before first main arm and `CONSUMED` only after both arms,
  both blind audits and paired summary succeed. Failed/aborted arms stay
  `INVOKED_RETIRED`; no seed reuse.

## Audits, endpoints, and gates

Prospective 2,100 ms per-decision audit ceiling. Both arms must pass independent
outcome-excluding legality, deal-parity, configuration (including candidates 6
and trials 4 both, depth 1 both, rollout cap 2500 both, candidate pool equity
control vs pareto_score_leave_exposure candidate, legacy utility, max_score
reply, paired sampling off, champion defaults, KLV2 loaded/hash and all frozen
clock/endgame fields), and clock audits before outcome analysis. Analyze only
after both main audits pass. Report W/D/L, paired cluster match-point delta and
95% CI (20,000 bootstrap resamples, seed 14730101), mean paired spread delta and
95% CI (seed 14730102), game-total times, decision maxima/buckets, and
action-difference statistics.

Screen gate (advance to independent confirmation only): both audits pass, mean
paired MP delta >= +0.02, and mean paired spread delta > 0. No adoption or
champion-default change is authorized by this screen. Any screen pass requires a
fresh independent confirmation on new seeds (60 clusters / 120 games per arm,
fresh block reserved after the screen) with prospective gate: both audits pass,
mean paired MP delta >= +0.03, 95% CI lower bound > 0, mean paired spread delta
> 0; champion adoption still requires the existing separate adoption/promotion
gate. A failed or inconclusive screen closes this candidate-pool route on these
seeds without retuning.

## Integrity

No outcome or hidden-state field is used for action selection or preflight. All
source/runtime/lexicon/KLV2/Macondo hashes are frozen explicitly before smoke,
including the compiled native extension and M1473 development diagnostic. No
unrelated concurrent writer files are modified or reverted. Historical M1472
seeds `20304291-20304312` remain `INVOKED_RETIRED` and are not reused.
