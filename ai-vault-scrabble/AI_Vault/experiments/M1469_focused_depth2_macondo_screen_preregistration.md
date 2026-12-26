# M1469: focused depth-2 top-3 x 8 Macondo screen

## Question and hypothesis

Can a **focused two-ply search** beat the current depth-1 6x4 champion under
the same 2,000 ms actor clock by reallocating search budget to deeper
opponent-reply lookahead on the three highest static-equity candidates with
eight trials each? Prior depth-2 probes used all six candidates at four trials
(M1382 proxy terminal screen: +0.0156 MP/root CI [-0.0078,+0.0417], failed
gate; M1275 development: -0.201 points/view CI [-1.240,+0.542]; M1383
conditional: +0.0125 MP/root CI [-0.0025,+0.0325], failed gate) or wider old
courts (M1295 E4+S8 budget96 lost -0.0875 MP on 20 clusters). M1452/M1453
shared-prefix clock attempts failed before game evaluation. M1469 is a new
search-allocation mechanism: narrower top-3 static support with doubled
per-candidate two-ply trials, rather than uniform six-root depth-1 sampling or
six-root depth-2. It tests whether deeper reply-aware evaluation on the most
promising static roots yields higher match points than the current shallow
six-root rollout.

No closed route is reused: M1465 trial scaling, M1466/M1468 common-rack pairing
(and its prior M1284 failure), M1463 canonical order, M1450/M1451/M1460
opponent-leave utility, M1418 top-12 width, M1420 rackout override, M1414/M1416
endgame/pre-endgame static adjustments, and M1424-M1426 margin-gate models are
excluded.

## Arms and conditions

- Control: current champion defaults (Rust depth-1, six candidates x four
  independent trials, equity candidate pool, max_score reply evaluation, legacy
  rollout utility, exact endgame threshold 6, score-sacrifice guard on,
  cooperative movegen deadline, 2,000 ms actor clock, 20 ms reserve, four
  workers each, uniform opponent rack model, no immediate-rackout override).
- Candidate: Rust depth-2 spread search on the top three static-equity
  candidates, eight trials per candidate (`--search-candidates 3 --search-trials
  8 --search-rollout-depth 2 --search-rollout-depth-ms-cap 1800`), same
  max_score reply evaluation, legacy rollout utility, equity candidate pool,
  exact endgame threshold 6, score-sacrifice guard on, cooperative movegen
  deadline, 2,000 ms actor clock, 20 ms reserve, four workers each, uniform
  opponent rack model, no immediate-rackout override.
- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, four
  workers each, pinned local data/model/runner.
- Smoke seed `20304269`: one fresh seat-swapped cluster, two games per arm,
  blind legality/deal/config/clock audit only.
- Main block `20304249-20304268`: 20 fresh NWL23/WESPA seat-swapped clusters,
  40 games per arm (80 total). Same block both arms; no interim outcome
  inspection. Reserve both rows before invocation; smoke retired after audits;
  main row `INVOKED_RETIRED` before control and `CONSUMED` only after both
  arms, both blind audits, and paired summary succeed.

## Outcome-blind development preflight

M1469 preflight on 60 fresh local Greedy-prefix public states (canonical sorted
unseen order, same agent seed per arm): focused depth-2 top-3x8 changed the
action vs champion on 12/60 games; deterministic repeats matched 60/60 for both
arms; candidate decision mean/p95/max 225.2/430.2/691.5 ms with zero over 2,000
or 2,100 ms (control mean/p95/max 109.1/175.8/1,073.6 ms). No outcome or
hidden-state field was read. Evidence: `M1469_development_preflight.json`.

## Audits, endpoints, and gates

Prospective 2,100 ms per-decision audit ceiling. Both arms must pass independent
outcome-excluding legality, deal-parity, configuration (including candidates
6/4 and trials 4/8, rollout depth 1/2, rollout cap 2500/1800, legacy utility,
max_score reply, paired sampling off, champion defaults/KLV2 loaded/hash), and
clock audits before outcome analysis. Report W/D/L, paired cluster MP delta and
95% CI (20,000 bootstrap resamples seed 14690101), mean paired spread delta and
CI (seed 14690102), game-total times, decision maxima/buckets, and
action-difference statistics.

Screen gate (advance to independent confirmation only): both audits pass, mean
paired MP delta >= +0.02, and mean paired spread delta > 0. No adoption or
champion-default change is authorized by this screen. Any screen pass requires
a fresh independent confirmation on new seeds (60 clusters / 120 games per arm)
with prospective gate: both audits pass, mean paired MP delta >= +0.03, 95% CI
lower bound > 0, mean paired spread delta > 0; champion adoption still requires
the existing separate adoption/promotion gate. A failed or inconclusive screen
closes this focused top-3x8 depth-2 route on these seeds without retuning.

## Integrity

No outcome or hidden-state field is used for action selection or preflight. All
source/runtime/lexicon/KLV2/Macondo hashes are frozen explicitly before smoke,
including the compiled native extension. No unrelated concurrent writer files
are modified or reverted.
