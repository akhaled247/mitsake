# M1465: trial-budget 6x16 Macondo screen

## Question and hypothesis

M1464 retrospective postmortem of 160 audited M1460/M1463 control games found
that the current 6x4 depth-1 champion uses only ~3-4% of its 2,000 ms decision
budget. On 36 stratified retrospective roots, four independent seeds of the
unchanged 6x4 search changed action on 7/36 (19.4%) roots (5/18 losses vs 2/18
wins), and a 6x16 arm differed from the 4-trial modal action on 3/36 roots (all
three in loss games where 4-trial seeds disagreed). The actionable failure mode
is Monte Carlo selection variance from only four independent trials per root
candidate.

M1465 asks whether spending a fraction of idle decision time on four times as
many independent depth-1 rollout trials per candidate (6 candidates x 16
trials) improves match points versus the unchanged 6x4 champion on fresh seeds.
This is a screen only; no default or adoption change follows from it.

No closed route is reused: M1450/M1451/M1460 opponent-leave utility is closed,
M1463 canonical unseen ordering is closed, M1420 rackout override and M1418
top-12 width are closed, and M1415/M1416 pre-endgame evaluation is closed. M1246
trial-budget 24 failed infrastructure before strength inference; M1465 tests a
different 16-trial budget under the current four-worker 2,000 ms panel protocol.

## Arms and conditions

- Control: current champion defaults (Rust depth-1, six candidates x four
  independent trials, equity candidate pool, max_score reply evaluation, legacy
  rollout utility, exact endgame threshold 6, score-sacrifice guard on,
  cooperative movegen deadline, 2,000 ms actor clock, 20 ms reserve, four
  workers each, uniform opponent rack model, no immediate-rackout override).
- Candidate: identical configuration and execution path except
  `--search-trials 16` (six candidates x sixteen independent trials).
- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, four
  workers each, pinned local data/model/runner.
- Smoke seed `20304103`: one fresh seat-swapped cluster, two games per arm,
  blind legality/deal/config/clock audit only.
- Main block `20304083-20304102`: 20 fresh NWL23/WESPA seat-swapped clusters,
  40 games per arm (80 total). Same block both arms; no interim outcome
  inspection. Reserve both rows before invocation; smoke retired after audits;
  main row `INVOKED_RETIRED` before control and `CONSUMED` only after both
  arms, both blind audits, and paired summary succeed.

## Outcome-blind development preflight

M1465 preflight on 60 fresh local Greedy-prefix public states (canonical sorted
unseen order, same agent seed per arm): 6x16 changed the action vs 6x4 on
14/60 games; deterministic repeats matched 60/60 for both arms; candidate
decision mean/p95/max 319.0/540.8/816.3 ms with zero over 2,000 ms (control
mean/p95/max 102.5/154.5/1,334.3 ms). No outcome or hidden-state field was read.
Evidence: `M1465_development_preflight.json`.

## Audits, endpoints, and gates

Prospective 2,100 ms per-decision audit ceiling. Both arms must pass independent
outcome-excluding legality, deal-parity, configuration (including `trials`=4
control vs 16 candidate, canonical unseen ordering disabled, legacy rollout
utility, champion defaults/KLV2 loaded/hash), and clock audits before outcome
analysis. Report W/D/L, paired cluster MP delta and 95% CI (20,000 bootstrap
resamples seed 14650101), mean paired spread delta and CI (seed 14650102),
game-total times, decision maxima/buckets, and action-difference statistics.

Screen gate (advance to independent confirmation only): both audits pass, mean
paired MP delta >= +0.02, and mean paired spread delta > 0. No adoption or
champion-default change is authorized by this screen. Any screen pass requires
a fresh independent confirmation on new seeds (60 clusters / 120 games per arm)
with prospective gate: both audits pass, mean paired MP delta >= +0.03, 95% CI
lower bound > 0, mean paired spread delta > 0; champion adoption still requires
the existing separate adoption/promotion gate. A failed or inconclusive screen
closes this 6x16 trial-budget route on these seeds without retuning.

## Integrity

No outcome or hidden-state field is used for action selection or preflight. All
source/runtime/lexicon/KLV2/Macondo hashes are frozen explicitly before smoke,
including the compiled native extension. No unrelated concurrent writer files
are modified or reverted.
