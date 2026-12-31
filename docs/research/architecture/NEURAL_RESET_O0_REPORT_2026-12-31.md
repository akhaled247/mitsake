# Neural Reset O0 Report — Deeper-Classical Confirmation (2026-12-31)

**Verdict: FAIL (promotion gate not met).** B (depth-2/candidates=12/
trials=8) does not confirm superiority over A (champion depth-1 court)
at the preregistered powered size: paired spread CI lower bound ≤ 0.
No promotion, no default change, no strength claim. O1 remains held
behind O0 per the options memo ranking; no further exploration runs
without Critic/owner direction.

## Execution audit

- Preregistration: `NEURAL_RESET_O0_PREREG_2026-12-31.md` (Critic PASS
  at dce202a7); runner `tools/o0_panel.py` sha256
  `e34a2966c4cd7991e9aa0a18c113927dd304a860d8f5e18b797cc11b3e730d92`
  (Critic implementation PASS at 64d54abc).
- Frozen invocation executed **exactly once**:
  `$env:SCRABBLE_ENGINE='rust'; mitsake\.venv\Scripts\python.exe docs\research\architecture\tools\o0_panel.py --seed-start 20304557 --clusters 250 --workers 8 --out docs\research\architecture\O0_RESULTS.json`
  (exit 0). Reserved official block 20304557–20304806 (M1487) transitioned
  RESERVED_NOT_INVOKED → INVOKED_RETIRED in `docs/plan/benchmark-seeds.md`
  after the run; next free official seed remains 20304807.
- Metering: CPU (worker process_time sum) **3,881.6 s = 1.078 core-hours**
  (cap 2.0); wall **563.3 s** (cap 60 min); 11,933 decisions; no
  stop-rule trigger (`stopped_reason: null`); stop checks evaluated
  per wave of 25 clusters as recorded in the runner output.

## Results (250/250 clusters valid, 0 invalid, max overrun 0.0 ms)

| Endpoint | B−A mean | SD | 95% CI (cluster bootstrap, 20,000) | Gate |
|---|---:|---:|---|---|
| Paired spread (primary) | +3.532 | 55.17 | [−3.352, +10.460] | **FAIL** (lower ≤ 0) |
| Paired MP (secondary) | +0.070 | 0.642 | [−0.010, +0.150] | reported, not gated |

Clock gate PASS (max overrun 0.0 ms ≤ 1 ms). The M0 pilot signal
(+10.83 spread / +0.15 MP over 100 clusters) does not confirm at
powered size: the point estimate shrinks by ~2/3 and the CI crosses
zero — consistent with the pilot having been an upward fluctuation
(pilot SEs: spread ≈5.6, MP ≈0.066; O0 estimates are within ~1.3 SE
of the pilot values, so no contradiction, just regression to a much
smaller true effect if any).

## Interpretation

At matched 1 s clocks, doubling candidates and adding depth-2 search
buys at most a few spread points on average, indistinguishable from
zero at n=250 clusters (MDE ≈9.8 spread). This closes the
deeper-classical-search direction as a *confirmed* strength lever at
this budget: further spend would need either ~4× clusters for +5
resolution or a qualitatively different mechanism, both requiring new
preregistration and owner/Critic approval. Results file:
`O0_RESULTS.json` (per-cluster rows included).
