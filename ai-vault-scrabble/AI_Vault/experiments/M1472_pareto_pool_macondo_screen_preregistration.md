# M1472: Pareto score/leave/exposure candidate-pool Macondo screen

## Question and hypothesis

The champion builds its six-candidate support purely from static equity
(`score + KLV2(leave)`), which ignores the handcrafted board-exposure term when
KLV2 is loaded. M1472 tests the existing opt-in candidate pool
`pareto_score_leave_exposure`, which admits Pareto-nondominated
score/leave/exposure candidates into the same six-root support and then runs
the unchanged depth-1 6x4 legacy rollout. This asks whether exposure-aware
candidate admission improves fresh-seed match points against pinned Macondo Zig
v1.0.8 `go auto` under the same 2,000 ms actor clock.

Prior evidence is development-only/archival: M1211 early-game Pareto root
admission changed 1/10 roots with held-out one-reply utility +0.559 points/view
(CI [0.000,+1.678]) and failed its activation/utility gates; M1347 supported-
action bingo exposure found current exposure 11.41% vs best admissible
alternative 8.91%. Neither tested the Pareto candidate pool in complete
Macondo games. Closed routes excluded: M1471/M1469 depth-2 variants, M1465
trial scaling, M1466/M1468 paired sampling, M1463 canonical ordering,
M1450/M1451/M1460 opponent-leave utility, M1418 top-12 width, M1419 equity
floor, M1420 rackout override, M1414/M1416 endgame/pre-endgame static
adjustments, and M1424-M1426 margin-gate models.

## Arms and conditions

- Control: current champion defaults (Rust depth-1, six candidates x four
  independent trials, `equity` candidate pool, max_score reply evaluation,
  legacy rollout utility, exact endgame threshold 6, score-sacrifice guard on,
  cooperative movegen deadline, 2,000 ms actor clock, 20 ms reserve, four
  workers each, uniform opponent rack model, no immediate-rackout override).
- Candidate: identical configuration except
  `--search-candidate-pool pareto_score_leave_exposure` (same six-root width,
  same depth-1 6x4 rollout, same utility/reply/endgame settings).
- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, four
  workers each, pinned local data/model/runner.
- Smoke seed `20304311`: one fresh seat-swapped cluster, two games per arm,
  blind legality/deal/config/clock audit only.
- Main block `20304291-20304310`: 20 fresh NWL23/WESPA seat-swapped clusters,
  40 games per arm (80 total). Same block both arms; no interim outcome
  inspection. Reserve both rows before invocation; smoke retired after audits;
  main row `INVOKED_RETIRED` before control and `CONSUMED` only after both
  arms, both blind audits, and paired summary succeed.

## Outcome-blind development preflight

M1472 preflight on 60 fresh local Greedy-prefix public states (canonical sorted
unseen order, same agent seed per arm): the Pareto pool changed the action vs
equity pool on 9/60 games; candidate decision mean/p95/max
200.2/358.6/1,755.1 ms with zero over 1,800/2,000/2,100 ms (control
mean/p95/max 119.0/175.3/1,134.4 ms). No outcome or hidden-state field was
read. Evidence: `M1472_development_preflight.json`.

## Audits, endpoints, and gates

Prospective 2,100 ms per-decision audit ceiling. Both arms must pass independent
outcome-excluding legality, deal-parity, configuration (including candidates 6
and trials 4 both, depth 1 both, rollout cap 2500 both, candidate pool equity
control vs pareto_score_leave_exposure candidate, legacy utility, max_score
reply, paired sampling off, champion defaults/KLV2 loaded/hash), and clock
audits before outcome analysis. Report W/D/L, paired cluster MP delta and 95%
CI (20,000 bootstrap resamples seed 14720101), mean paired spread delta and CI
(seed 14720102), game-total times, decision maxima/buckets, and
action-difference statistics.

Screen gate (advance to independent confirmation only): both audits pass, mean
paired MP delta >= +0.02, and mean paired spread delta > 0. No adoption or
champion-default change is authorized by this screen. Any screen pass requires
a fresh independent confirmation on new seeds (60 clusters / 120 games per arm)
with prospective gate: both audits pass, mean paired MP delta >= +0.03, 95% CI
lower bound > 0, mean paired spread delta > 0; champion adoption still requires
the existing separate adoption/promotion gate. A failed or inconclusive screen
closes this candidate-pool route on these seeds without retuning.

## Integrity

No outcome or hidden-state field is used for action selection or preflight. All
source/runtime/lexicon/KLV2/Macondo hashes are frozen explicitly before smoke,
including the compiled native extension. No unrelated concurrent writer files
are modified or reverted.
