# M735 disposition: champion-action counterexample discovery

**Date:** 2026-11-19. **Primary family:** Root candidate generation/action support (streak 1 after M734 Opponent). **Status:** completed diagnostic; no strength inference.

## Integrity and execution

The preregistered local NWL23 cohort completed with 80 public roots from 80 games (40 in each bag band). The pilot stage evaluated 80 roots on 8 common worlds each. Frozen bag-band/legal-move matching selected 20 disjoint pairs (10 per band); 40 roots received 128-world holdout evaluation. All 120 worker panels completed within the 180s per-root cap, and the outer one-shot run completed in 2,095.7s under 3,600s. The independent integrity audit passed cohort and freeze hashes, unique seeds/root identities, action matrix dimensions and finite values, exact call counts, deterministic pair selection/calipers, pilot/holdout stream separation, and independent bootstrap recomputation.

Fixture 7350002 was retired after a launcher import-path failure before game start, with no data. Amendment 04 corrected the path; fresh fixture 7350003 passed the complete one-root feasibility test in 34.36s. Fixtures 7350001-7350003 are retired. Source seeds 7350201-7350280 were used; the entire registered frame 7350201-7350600 is retired after the one-shot collector. No Macondo target seed was used; next fresh Macondo seed remains 20296938.

## Primary result

The preregistered mined-minus-matched-control contrast in champion-action holdout simple regret was **+2.1505 points/root**, paired-root bootstrap 95% CI **[-0.6326, +5.5810]** (20,000 resamples; seed 7351901). The positive point estimate did not meet the advancement rule (mean >=+0.50 and lower endpoint >0), and the interval did not meet the evidence-against rule (upper endpoint <=0). Classify as **inconclusive**. The result neither confirms nor falsifies whether the pilot disagreement screen enriches roots for actual champion-action regret.

This is a bounded diagnostic: regret is relative to the fixed 12/13-action support and native legal-state depth-2/max-score evaluator, which is not an independent game-theoretic oracle. It establishes no improvement in match spread, general playing strength, or tournament performance. Do not tune the screen on these heldout roots or promote a candidate.

## Reproduction and artifacts

Run `cd mitsake; .venv/Scripts/python.exe scripts/m735_audit.py` to independently verify the frozen result. Primary data: `M-735_public_cohort.json`, `M-735_pilot_scores.json`, and `M-735_holdout_results.json`; result: `M-735_analysis.json`; audit: `M-735_integrity_audit.json`; source/runtime freeze: `M-735_source_freeze_v02.json`; one-shot runner evidence: `worker-state/M-735-source-collector.worker.json` and `bench-external/M-735_source_collection.log`. Full reproduction requires the frozen source/native inputs and 80 + 40 per-root evaluations; never rerun collection on retired seeds.

No production defaults, champion, official Macondo ladder, or EX-182 criteria changed.
