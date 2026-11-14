# M-332: wide-GADDAG posterior particle curve

## Disposition

Neither 96 nor 128 particles passed the preregistered combined cost and root-action screen. **128 particles improved ESS and reached 17/20 root-action agreement with the 64-particle reference, but its update tail was too expensive.** The 96-particle treatment was faster than 128 but agreed on only 15/20 roots. This reused-data diagnostic provides no strength evidence and consumed no seeds.

## Results

Both budgets completed 20 paired M-315 states with no exceptions or posterior fallbacks. All arms used the wide GADDAG, temperature 3, 12 candidates, 64 trials, and the same state-derived seeds.

| Budget | Update p50 / p90 / max (ms) | Mean ESS (64 reference: 34.72) | Root action agreement | Median TV from 64 | Diagnostic gate |
|---:|---:|---:|---:|---:|---|
| 96 | 258.8 / 1,873.1 / 4,915.8 | 51.74 | 15/20 | 0.333 | Fail: update median and agreement |
| 128 | 252.6 / 2,530.3 / 6,797.7 | 69.20 | 17/20 | 0.500 | Fail: update median and p90 |

Within the same paired script, the 64-particle GADDAG reference's posterior-update p50/p90 was 139.8/1,281.8 ms for the 96 comparison and 145.2/1,269.8 ms for the 128 comparison. Thus both larger budgets cost more than their paired 64-world reference. Median total decision wall time was 6,677/6,561 ms for treatment and 6,603/6,561 ms for the corresponding 64 reference; many decisions exceeded the configured 6,000 ms internal cap, so these are diagnostic timings, not a court-compute claim.

## Measurement limitation

The preregistration compared `sampling_seconds` (full posterior update) with M-331's `native likelihood` call-time p50/p90. These are different measurement scopes. This was a preregistration metric mismatch. The fixed screen still rejects both candidates: 96 misses its root-agreement floor as well as the p50 ceiling; 128 misses both cost ceilings. The paired same-run 64 references also show higher full-update time for both candidates. No threshold was changed after observing outcomes.

The data suggest a real tradeoff between particle support and root stability, but do not establish that the 128-world posterior improves held-out prediction or competitive play. The expensive tail (up to 6.8s for posterior update alone) rules out adopting a fixed 128-world budget under the current decision constraints.

## Artifacts and reproduction

- [Preregistration](M-332_wide-gaddag-particle-curve_preregistration.md)
- [Aggregate report](M-332_wide_particle_curve.json)
- Per-budget rows: `M-332_wide_particle_curve_96.json` and `M-332_wide_particle_curve_128.json`
- Script: `mitsake/scripts/m332_wide_particle_curve.py`
- Trace SHA-256 is inherited from M-315: `21dea097a30e2cd3ce447b78f389ed3b4c3d6fc483da8776d5f8c85298f1ee14`.

Next fresh strength seed remains `20266249`. Do not use these M-315 rows as strength evidence or tune a new budget policy on them and then report it as held out.
