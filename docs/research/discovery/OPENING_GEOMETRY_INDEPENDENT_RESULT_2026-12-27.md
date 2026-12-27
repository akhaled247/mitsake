# Opening-geometry independent continuation result (2026-12-27)

**Preregistered before measurement:** `OPENING_GEOMETRY_INDEPENDENT_2026-12-27.md`.
Fresh local NWL23/WESPA opening roots from seeds `148700001-148700061`
(60 legal-opening roots; seed `148700013` had no legal opening play and was
skipped before any continuation value). No official seeds, no engine changes.

**Scope checks passed:** 41 held-out switch fold decisions, **164 matched donor
pairs** (`41*4`), **8,272** own-response evaluations (within the 33,600
dynamic cap), 4,636 labeled refill evaluations, zero old/new opponent passes
and zero old/new own pass mass. Sibling metrics: 60/60 deals had an equal-score
same-physical-leave sibling in top6, 33 had a non-symmetric sibling, 54
transposed twins in support; 360 support slots/205 distinct orbits; 41 switches
(20.5 per-deal average).

**Continuation B used deterministic greedy maximum-score play for both the
opponent reply and our next response (no KLV2 leave value in continuation).
Sums divided by 480 (120 fold decisions × 4 donors, implicit unchanged
zeros):**

| Quantity | Sum | Mean points per fold-donor |
|---|---:|---:|
| Opponent greedy score saved | 96.0 | **+0.2000** |
| Own next greedy score gain | -133.4857 | **-0.2781** |
| Net greedy (saved + own gain) | -37.4857 | **-0.0781** |

Descriptive per-deal standard errors: opponent saved 0.1501, own gain 0.2141,
net 0.2306.

**Decision (per preregistered continuation gate):** require opponent greedy
score saved >0 and net greedy >0. The opponent score saving is positive but
small, while the own next-turn greedy score is lower by more; net is negative.
Therefore **stop defense-only opening-geometry work** on this lead. Do not
tune the geometry/continuation on these deals, launch a Macondo match, alter
engine/defaults, or train a defense-only evaluator from this result. The
static-equity horizon advantage (`OPENING_GEOMETRY_HORIZON_2026-12-27.md`) did
not persist under an independent greedy continuation and fresh local deals.

Artifacts: `OPENING_GEOMETRY_INDEPENDENT_RESULT_2026-12-27.json`,
`docs/research/discovery/tools/opening_independent.py`, and the preregistration
above.
