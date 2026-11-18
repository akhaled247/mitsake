# M690 allocator core validation (pre-data)

**Status:** Partial Tier 1 only. No cohort, rollout matrix, or seed data used.

The pure PSSH/UCB1 schedules now request one action/scenario reward at a time through a callback, so selector code cannot inspect unrequested scenario outcomes or reference matrices. The public two-decision rollout wrapper is implemented in `mitsake/scrabble_engine/m690_rollout.py`. Twelve focused tests passed in the latest run (`12 passed in 7.10s`): exact 24-call schedules and elimination, native-order tie behavior, UCB1 allocation, access limited to sampled exploration outcomes, integration ordering that scores references only after both selectors finish, legal native top-four support, deterministic hidden-world-invariant rollout despite a deliberately changed concealed rack/bag and RNG state, tile conservation, disjoint exploration/reference-batch namespaces, native max-score parity with Python Greedy maximum score on three fixtures, reference stability/regret, bag-empty terminal go-out, no-play fallback, and phase-boundary classification. Fixture seed 6901021 was instantiated only in the synthetic call-order test; amendment 05 records that no game outcome was generated.

During development, the first schedule test expected the wrong PSSH survivor pair; the implementation selected the top two means in stable index order, while the fixture's fourth action was below action zero. The assertion was corrected before any game outcome data. Subsequent focused runs passed 3/3, then 4/4, then 5/5 as rollout and seed-domain checks were added. This was a test-fixture correction, not an algorithm change after benchmark outcomes.

This does **not** complete Tier 1 or satisfy the M690 pre-data gates. Still required: final independent audit of action/reply legality and reward identity, actual native release build and hash freeze, the 12-root parent-enforced Tier 2 run, then the development/held-out runner gates. The phase-stratified collector/cohort freezer, telemetry/evaluation workers, Tier 2 watchdog, and paired bootstrap analyzer are implemented but unrun. No M690 source-frame seeds are reserved or used. Do not treat the core test as feasibility or strength evidence. Amendments 02-07 document native max-score replies, four-action eligibility and Tier 2 frame `6901101-6901300` (not reserved/used), phase stratification, the isolated 6901021 synthetic fixture, pre-outcome support freezing, and held-out data-quality criteria.

Reproduction from `C:\GitHub\scrabble\mitsake`:

```powershell
.\.venv\Scripts\python.exe -m pytest --override-ini addopts= -q tests/test_m690_allocator.py
```
