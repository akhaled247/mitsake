# M1383 closeout — conditional depth-2 rule failed MP gate

## Result

The fixed rule (depth-2 spread iff bag <=14 or actor trailing) was tested on 100 fresh, source-cluster-disjoint roots, 25 in each prespecified stratum, with four paired terminal worlds/root. Candidate changed 21 actions. Current depth-1 W-D-L was 232-2-166; conditional depth-2 was 237-2-161. Mean candidate-minus-depth1 match points were +0.0125/root (20,000-resample cluster 95% CI [-0.0025,+0.0325]); mean spread was +2.3275 (95% CI [+0.1450,+4.9626]). The registered +0.02 and CI-lower>0 requirements failed. No external match or production/default change.

Depth-1 root latency p50/p95/max was 69.7/231.1/421.5ms; the conditional arm was 125.6/466.2/1,693.5ms. Projected chooser time at 12.307 decisions/game was 1.146s vs 2.439s. This remains a root-based projection, not measured game-total time.

## Integrity and cohort amendment

The first cohort preflight found only 109 distinct unused M1372 game clusters across the four turn strata because strata overlap by game. No actions or outcomes were used. Amendment 01 reduced the prospective quota from 48 to 25 per stratum and assigned clusters with deterministic max-flow; 100 unique clusters passed. All actions were locked before terminal evaluation. Independent replay reproduced both intervals; source strata, unique clusters/world seeds, locked hashes, and hidden-field exclusion passed. No sampled rack/bag assignment was saved.

Artifacts: `M1383_conditional_depth2_preregistration.md`, `M1383_source_freeze.json`, `M1383_actions_locked.json`, `M1383_terminal_progress.jsonl`, `M1383_terminal_results.json`, and `mitsake/scripts/m1383_conditional_depth2.py`.
