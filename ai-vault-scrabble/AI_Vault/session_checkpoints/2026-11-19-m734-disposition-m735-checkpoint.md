# Continuation checkpoint: M734 feasibility failure / M735 route

## M734

M734 stopped before target reservation. Tier1 passed 27 focused tests. Tier2 used standard SIMMING helper timeout 600s and child cap 420s. Four HASTY arm panels completed; first SIMMING/max-score panel timed out at 420.36s, three SIMMING arms were not launched. Full fixture took 606.80s. Tier2 one-shot was invoked by `python scripts/m734_tier2.py --help`; the script has no CLI parser, so it ignored `--help` and ran the already-reserved fixture. This interface defect is recorded; do not rerun. Worker tree was killed/reaped. HASTY outputs were not opened for scores and remain quarantined. Retire local fixture seeds 7340001-7340002. No M734 target seed reserved or used; proposed 20296938-20296997 remain unreserved, next fresh Macondo seed 20296938. M704 strength remains untested. No default/champion/EX-182 change.

Artifacts: `experiments/M-734_disposition.md`, `M-734_tier2_disposition.json`, Tier1 validation, Tier2 freeze, worker state under `experiments/worker-state/M-734-tier2/`.

## M735 active

M735 Root candidate generation/action support preregisters matched discovery for regret of the actual frozen champion-selected action. It is diagnostic only. Uses fresh local public roots, 8-world pilot, disjoint 128-world holdout, 12/13 action support, matching by bag band and legal-move count. No M733 roots/data reused. Source frame 7350201-7350600 and fixture frame 7350001-7350020 are not reserved.

Pure selection/matching/bootstrap helpers and explicit champion adapter exist; 8 focused tests pass. An inventory-consistent handcrafted public-view smoke (bag 85, opponent rack 7, unseen 92) selected the same legal champion move twice and found it in native union top-12 among 3,140 plays. An earlier inconsistent public view is excluded and retires fixture ID 7350001. This is not full Tier1. Next implement seeded sampler/evaluator, support parity, tile conservation, and timeout checks; then run Tier2 only after reservation and freeze. Do not reserve source frame until Tier1/Tier2, freeze, and collision audit pass. Preserve dirty workspace; no commit.

## Verified M733 result

M733 diagnostic mining passed only for regret of static top-equity candidate 0, not the champion-selected action: +1.7964143 points/root, frozen 95% root bootstrap [+0.7888469,+3.0048992]. All 40 holdout roots had bag 11-20, mined mean legal count 449.85 vs random 281.40. All source IDs 7330201-7330600 retired. See `experiments/M-733_disposition.md` and interpretation amendment. Never reuse its data for M735 confirmation.
