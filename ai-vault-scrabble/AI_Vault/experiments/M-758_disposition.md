# M758 disposition: parallel paired allocation screen

## Plain-language result

All eight preregistered games completed with intact traces, valid Mitsake and Macondo process CPU coverage, paired initial rack/bag fingerprints, and no cap fallback. The comparison failed its defining equal-root/equal-work condition, so the spread differences are descriptive only and do not estimate the effect of paired allocation.

The reason is candidate cardinality. `equity_score_union` produced a dynamic root set larger than 12 on many control decisions. Uniform control evaluated every root at eight trials each. The treatment ran only when the root count was exactly 12; on other decisions it correctly failed closed to the legal equity-top action. Thus it used less compute and a narrower action support than control.

## Frozen protocol and integrity

- Control: `uniform8_parallel`, 8 trials per root, 16 configured workers.
- Treatment: `parallel_paired_sequential_halving`, 12 roots and 96 scheduled evaluations when active, 16 configured workers.
- Both arms used NWL23, `equity_score_union`, depth 2, the 6,000 ms cap, pinned Macondo v0.13.9 SIMMING, and seat-swapped game pairs.
- Seeds 20297196 and 20297197 completed once in each arm. Initial search rack, opponent rack, and remaining-bag fingerprints matched between arms for each seed and seat.
- All four cells completed; collector and helper process CPU coverage passed. Macondo helper counts matched the traced Macondo turns. No default or champion changed.

## Protocol failure and descriptive outcomes

The control completed 3,096 and 3,472 full candidate evaluations on the two seed clusters. At eight trials per root, these correspond to 387 and 434 evaluated roots. Treatment completed 2,208 and 2,016 evaluations: 23 and 21 active decisions at 96 evaluations each. The treatment/control evaluation fractions were 0.713 and 0.581. Treatment activity records show 44 active decisions; two decisions failed closed because the exact 12-root requirement was unavailable.

| Seed | Uniform mean spread | Treatment mean spread | Descriptive difference | Treatment/control evaluations |
|---:|---:|---:|---:|---:|
| 20297196 | -69.5 | -57.5 | +12.0 | 2,208 / 3,096 |
| 20297197 | -19.5 | +57.0 | +76.5 | 2,016 / 3,472 |

Both arms finished 1–3 W/L. The four-game descriptive mean spread difference was +44.25, but no confidence interval or strength claim is reported because the action support and compute budgets differed. Both arms had zero recorded cap hits and zero depth-1 fallback evaluations. The treatment's lower decision wall and CPU also reflect fewer evaluations and cannot establish better efficiency at equal work.

## Diagnosis and next experiment

This is a protocol/implementation-scope failure, not evidence for or against sequential halving. The local correctness fixture had exactly 12 roots, but the whole-game `equity_score_union` root count was not fixed. M758's fail-closed treatment behavior worked as preregistered; the control was not constrained to the same root count. The control path also lacks complete per-root telemetry for the legacy uniform allocator, which made the mismatch harder to detect before seed use.

Next, preregister M759 using a genuinely fixed-width candidate set and symmetric fail-closed behavior. Compare uniform and paired allocation on the same 12 ranked roots and exactly 96 scheduled evaluations per eligible decision. Add per-decision root IDs, active/inactive status, work totals, and all 16 worker counts to the frozen collector audit. Keep the candidate package opt-in and use fresh seed 20297198 onward only after those gates pass.

## Artifacts and reproduction

- Preregistration: `M-758_parallel_paired_halving_preregistration.md`
- Source freeze and seed reservation: `M-758_source_freeze.json`, `M-758_seed_reservation.json`
- Integrity/protocol audit: `M-758_integrity_audit.json`
- Raw panels and process records: `M-758_data/<arm>/<seed>/`
- Descriptive aggregation: `M-758_aggregate.json`
- Reproduce aggregate: `cd mitsake; .venv/Scripts/python.exe scripts/m758_aggregate.py`

Seeds 20297196–20297197 are retired. The next fresh official seed is 20297198. Preserve the current champion and production defaults.
