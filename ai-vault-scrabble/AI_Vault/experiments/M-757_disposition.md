# M757 disposition: equal-budget serial allocation screen

## Plain-language result

Paired sequential halving beat uniform allocation by +24.5 and +41.5 points on the two preregistered seed clusters, for a descriptive mean paired difference of +33.0. Both arms used the same initial racks and bag for each seed. Each arm won 1 of 4 games. The result is promising but only two independent seed clusters; it is not confirmation and does not establish greater playing strength.

The sequential-halving arm also had fewer observed cap hits (11 vs 20), fewer fallback trials (102 vs 759), lower Mitsake CPU (205 vs 252 seconds) and lower Mitsake decision wall (202 vs 249 seconds). It completed fewer full depth-2 trials (4,266 vs 5,201) because of cap interruptions. Both arms ran serially, as required by the current allocator validation, so this result does not establish how sequential halving behaves in M752's 16-worker parallel path. No defaults or champion settings changed.

## Frozen comparison

- Control: serial uniform allocation, 8 trials/candidate, 12-candidate parameter, `equity_score_union`.
- Treatment: serial `paired_sequential_halving`, 8-trial parameter. Existing exact-budget test confirms 12 roots and 96 nominal evaluations per root decision, with schedule `[2,2,2,2,2,2,6,6,6,14,26,26]`.
- Both used NWL23, depth 2, score evaluation, legacy transition, spread objective, 6000ms cap and pinned Macondo v0.13.9 SIMMING on the same 16-logical-CPU host. Macondo used 16 expected workers; Mitsake was serial in both arms.
- Four arm-seed clusters (two seats each) completed with valid collector/helper CPU coverage and matching initial rack/bag fingerprints across arms within each seed. No cluster was truncated.

## Per-seed results

| Seed | Uniform mean spread | Halving mean spread | Difference |
|---:|---:|---:|---:|
| 20297194 | -109.5 | -85.0 | +24.5 |
| 20297195 | -16.5 | +25.0 | +41.5 |

Pooled mean spread was -63.0 for uniform and -30.0 for sequential halving. Both arms had W/L 1?3. The two seed deltas are not a reliable estimate of the population effect.

| Resource/search measure | Uniform | Paired halving |
|---|---:|---:|
| Mitsake CPU | 251.5 s | 205.2 s |
| Macondo helper CPU | 7,728.8 s | 5,819.5 s |
| Mitsake/Macondo CPU ratio | 3.25% | 3.53% |
| Mitsake decision wall | 248.8 s | 201.8 s |
| Macondo decision wall | 663.7 s | 444.2 s |
| Mitsake/Macondo decision-wall ratio | 37.48% | 45.42% |
| Full depth-2 trials | 5,201 | 4,266 |
| Cap hits / fallback trials | 20 / 759 | 11 / 102 |

## Interpretation and next step

This supports further investigation of equal-budget sequential allocation but does not validate a deployable improvement. The observed cap/fallback reductions and positive paired spreads are a useful mechanism signal; the lower completed trial count shows that registered nominal evaluations were interrupted in whole-game operation. Preserve the negative/uncertain M756 result and do not claim that more uniform trials help.

Next: inspect the existing parallel rollout worker scheduler and design a staged, barrier-synchronized paired-halving allocator. Keep it opt-in. Before fresh matches, verify exact root coverage/budget, shared-world marginal parity, fallback accounting, legality, native determinism and CPU coverage. Then compare parallel uniform and parallel paired halving on fresh seat-swapped clusters with matched settings and frozen analysis. This directly tests whether the M757 allocation signal survives in the M752 16-worker path.

## Seeds and artifacts

Seeds 20297194 and 20297195 were used in both arms within this paired M757 experiment and are retired. The next fresh official seed is 20297196. See `M-757_aggregate.json`, raw `M-757_data/<arm>/<seed>/` files, preregistration, source freeze, seed reservation and sampler preflight. The existing champion and production defaults remain unchanged.
