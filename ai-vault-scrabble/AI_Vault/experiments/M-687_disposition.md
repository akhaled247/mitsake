# M687 disposition: exact-reference completion below gate

**Date:** 2026-11-16  
**Primary family:** Runtime, correctness, and measurement infrastructure.  
**Algorithm hypothesis:** Not tested; M683 public-observation MCTS remains unadjudicated.

M686 supplied ten public roots per split. M687 froze the first ten per split and top-four static-equity first-root supports before exact evaluation. Development exact physical-index evaluation completed on 7/10 roots. Three roots hit the parent-enforced 60-second deadline; all three workers were killed and reaped. The other seven completed the four-action exact computation within the 250,000-expansion / 2 GiB bounds. The preregistered gate required at least 8/10 development roots, so heldout exact feasibility was not opened. Exact score values and action rankings were neither printed nor persisted.

This is a feasibility failure of the exact-reference procedure on the selected development set, not evidence for or against MCTS. The failed roots are not replaced, caps are not raised, and the M686 cohort is not retuned. M687 seed origins 6860002, 6860004, 6860006, 6860009, 6860015, 6860017, 6860024, 6860031, 6860034, and 6860038 are retained only as recorded public roots; do not use this partially feasible set for confirmatory algorithm-value claims.

## Evidence and artifacts

- M686 quota cohort file SHA-256: `e6a75cc5ddae0dfdec4664f3d40bfba2e96219e933e790dfb2313b1ac171762e`; embedded cohort digest `7ec600ca6332a13a82aa325a94bad1fe19b8a7ff6b0990cb698139fcbe121288`.
- M687 source freeze SHA-256 (embedded): `8c978b53de7ff9ae040c08b8d6cc1078a957966541cac9bb0a9bd7587da968ca`.
- Root/action support freeze file SHA-256: `1f7665896973b22612249ca410d4c888afc2c8d84a039aeff3eb8587f7a7c131`.
- Development result file SHA-256: `17402d90a82c894e31c6ff3b2d8b6490a4e764bfdd0d638df757e18aabd1f64e`.
- Feasibility gate: 7/10 complete; 3 TIMEOUT; zero integrity failures; all workers exited. Heldout exact feasibility was not run.
- Exact values persisted: no. MCTS simulations or Macondo matches: none.

## Next research direction

The largest observed blocker is now clear: root generation can be handled with quota sampling, but an exact two-decision reference still times out on 3/10 development roots. Do not spend another cohort on the same exact reference without a materially different decomposition. The next slate compares (1) live competitive evaluation of public-observation search, which avoids exact local root values; (2) belief-state inference validated on fresh Macondo rack observations; and (3) a frozen Macondo reply-policy model integrated into rollout. Select the highest-impact route after documenting mechanism, compute, and independent confirmation requirements. Preserve M683/M687 as infrastructure and counterexample evidence; no default, champion, or EX-182 change.
