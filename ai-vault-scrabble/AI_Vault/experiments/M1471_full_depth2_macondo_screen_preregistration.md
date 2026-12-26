# M1471: full depth-2 6x4 spread Macondo screen

## Question and hypothesis

Does making the complete playable champion policy use depth-2 legacy spread
search (six static-equity candidates x four trials, 1,800 ms inner cap) instead
of depth-1 6x4 legacy search improve fresh-seed match points against pinned
Macondo Zig v1.0.8 `go auto` under the same 2,000 ms actor clock?

This is the first complete-game Macondo panel of the unchanged six-root
depth-2 spread court. Prior evidence is development-only: M1275 local screen
(mean -0.201 points/view, CI [-1.240,+0.542]); M1382 96-root terminal proxy
(+0.015625 MP/root, CI [-0.0078125,+0.0416667], failed its +0.02 gate, p95/max
639/899 ms); M1383 conditional depth-2 proxy (+0.0125 MP/root, CI
[-0.0025,+0.0325], failed gate); M1295 used a different 12-root union budget-96
court and lost; M1452/M1453 shared-prefix clock experiments stopped before
game evaluation; M1469's top-3x8 focused variant failed its Macondo screen
(-0.0875 MP). None evaluated the full six-candidate depth-2 spread policy in
complete audited games with the current opponent configuration, so M1471 tests
whether the positive point estimates and compounding over complete play
translate to actual match points.

No closed route is reused: M1465 trial scaling, M1466/M1468 common-rack
pairing, M1463 canonical ordering, M1450/M1451/M1460 opponent-leave utility,
M1418 top-12 width, M1420 rackout override, M1414/M1416 endgame/pre-endgame
static adjustments, M1424-M1426 margin-gate models, and M1469 top-3x8 focused
depth-2 are excluded.

## Arms and conditions

- Control: current champion defaults (Rust depth-1, six candidates x four
  independent trials, equity candidate pool, max_score reply evaluation, legacy
  rollout utility, exact endgame threshold 6, score-sacrifice guard on,
  cooperative movegen deadline, 2,000 ms actor clock, 20 ms reserve, four
  workers each, uniform opponent rack model, no immediate-rackout override).
- Candidate: Rust depth-2 spread search with the same six static-equity
  candidates and four trials (`--search-candidates 6 --search-trials 4
  --search-rollout-depth 2 --search-rollout-depth-ms-cap 1800`), same
  max_score reply evaluation, legacy rollout utility, equity candidate pool,
  exact endgame threshold 6, score-sacrifice guard on, cooperative movegen
  deadline, 2,000 ms actor clock, 20 ms reserve, four workers each, uniform
  opponent rack model, no immediate-rackout override.
- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, four
  workers each, pinned local data/model/runner.
- Smoke seed `20304290`: one fresh seat-swapped cluster, two games per arm,
  blind legality/deal/config/clock audit only.
- Main block `20304270-20304289`: 20 fresh NWL23/WESPA seat-swapped clusters,
  40 games per arm (80 total). Same block both arms; no interim outcome
  inspection. Reserve both rows before invocation; smoke retired after audits;
  main row `INVOKED_RETIRED` before control and `CONSUMED` only after both
  arms, both blind audits, and paired summary succeed.

## Outcome-blind development preflight

M1471 preflight on 60 fresh local Greedy-prefix public states (canonical sorted
unseen order, same agent seed per arm): full depth-2 6x4 changed the action vs
depth-1 on 12/60 games; candidate decision mean/p95/max 249.6/517.9/827.0 ms
with zero over 1,800/2,000/2,100 ms (control mean/p95/max 108.2/246.7/998.0
ms). No outcome or hidden-state field was read. Evidence:
`M1471_development_preflight.json`.

## Audits, endpoints, and gates

Prospective 2,100 ms per-decision audit ceiling. Both arms must pass independent
outcome-excluding legality, deal-parity, configuration (including candidates 6
and trials 4 both, rollout depth 1/2, rollout cap 2500/1800, legacy utility,
max_score reply, paired sampling off, champion defaults/KLV2 loaded/hash), and
clock audits before outcome analysis. Report W/D/L, paired cluster MP delta and
95% CI (20,000 bootstrap resamples seed 14710101), mean paired spread delta and
CI (seed 14710102), game-total times, decision maxima/buckets, and
action-difference statistics.

Screen gate (advance to independent confirmation only): both audits pass, mean
paired MP delta >= +0.02, and mean paired spread delta > 0. No adoption or
champion-default change is authorized by this screen. Any screen pass requires
a fresh independent confirmation on new seeds (60 clusters / 120 games per arm)
with prospective gate: both audits pass, mean paired MP delta >= +0.03, 95% CI
lower bound > 0, mean paired spread delta > 0; champion adoption still requires
the existing separate adoption/promotion gate. A failed or inconclusive screen
closes this full depth-2 6x4 route on these seeds without retuning.

## Integrity

No outcome or hidden-state field is used for action selection or preflight. All
source/runtime/lexicon/KLV2/Macondo hashes are frozen explicitly before smoke,
including the compiled native extension. No unrelated concurrent writer files
are modified or reverted.
