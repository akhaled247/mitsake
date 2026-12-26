# M1463: canonical unseen-ordering Macondo screen

## Question and basis

M1461 demonstrated that the default champion's selected action depends on
`PublicView.unseen` Counter insertion order, which `Game.public_view` derives
from hidden opponent-rack/bag order: permuting only key order changed 41/60
M1372 public-view actions and 10/60 fresh live-game actions for the same seed.
M1462 implemented an explicit opt-in runtime module
(`mitsake/scrabble_engine/m1462_canonical_unseen.py`) that canonicalizes
unseen key order by sorting at the native depth-1/depth-2 search and Python
sampling boundaries. Its focused test passed.

M1463 asks whether selecting the canonical-public-state action improves real
match points versus the unchanged champion on fresh seeds. This is a screen
only; no default change follows from it. M1450/M1451/M1460 opponent-leave route
is closed and not reused.

## Arms and conditions

- Control: current champion defaults (Rust depth-1, six candidates x four
  trials, equity pool, max_score reply, legacy utility, exact endgame threshold
  6, score-sacrifice guard on, cooperative movegen deadline, 2,000 ms actor
  clock, 20 ms reserve, four workers each, uniform opponent rack model, no
  immediate-rackout override, existing unseen Counter order).
- Candidate: identical settings plus `--canonical-unseen-order` through
  `mitsake/scripts/m1463_canonical_unseen_panel.py`, which explicitly installs
  `m1462_canonical_unseen.install_canonical_unseen()` before games start and
  records `search_canonical_unseen_order=true` /
  `canonical_unseen_patch_module="m1462_canonical_unseen"`.
- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, four
  workers each, pinned local data/model/runner.
- Smoke seed `20304082`: one fresh seat-swapped cluster, two games per arm,
  blind legality/deal/config/clock audit only.
- Main block `20304062-20304081`: 20 fresh NWL23/WESPA seat-swapped clusters,
  40 games per arm (80 total). Same block both arms; no interim outcome
  inspection. Reserve both rows before invocation; smoke retired after audits;
  main row `INVOKED_RETIRED` before control and `CONSUMED` only after both
  arms, both blind audits, and paired summary succeed.

## Preflight evidence (outcome-blind)

M1462 focused test passed (raw order dependence, patch invariance, idempotent
install/restore). M1463 fresh local preflight on 60 Greedy-prefix games:
canonical candidate changed action on 12/60 games vs control, canonical
live-vs-sorted invariance matched 60/60, candidate max decision 332.5 ms with
zero >2,000 ms; full numbers in `M1463_development_preflight.json`.

## Audits, endpoints, and gate

Prospective 2,100 ms per-decision audit ceiling. Both arms must pass
independent outcome-excluding legality, deal-parity, configuration (including
`search_canonical_unseen_order`, `canonical_unseen_patch_module`,
`search_rollout_utility=legacy`, KLV2 loaded/hash and champion defaults), and
clock audits before outcome analysis. Report W/D/L, paired cluster MP delta
and 95% CI (20,000 bootstrap resamples seed `14630101`), mean paired spread
delta and CI (seed `14630102`), game-total times, decision maxima/buckets, and
action-difference statistics.

Screen gate (advance to independent confirmation only): both audits pass,
mean paired MP delta >= +0.02, and mean paired spread delta > 0. No adoption
or champion-default change is authorized by this screen; any pass requires a
fresh independent confirmation and existing adoption criteria. Failure or
inconclusive result closes this canonical-order route without retuning on
these seeds.

## Integrity

No outcome or hidden-state field is used for action selection or preflight.
All source/runtime/lexicon/KLV2/Macondo hashes are frozen explicitly before
smoke, including the compiled native extension. No unrelated concurrent
writer files are modified or reverted.
