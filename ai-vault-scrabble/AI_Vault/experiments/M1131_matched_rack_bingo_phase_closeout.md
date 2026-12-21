# M1131 matched, phase-stratified rack bingoability

**Finding: the depth-2 arm had lower rack-intrinsic bingoability early, with an uncertain overall difference.** Replayed all 1,893 M1126 Mitsake decision-start racks on an empty board, compared control and depth-2 within each of the 40 matched seed clusters, and bootstrapped cluster-mean rate differences (depth-2 minus control; 10,000 resamples).

| Bag phase | Control | Depth 2 | Paired cluster delta | 95% bootstrap interval |
|---|---:|---:|---:|---:|
| Early | 68/401 (17.0%) | 55/397 (13.9%) | -3.47 pp | [-6.55, -0.44] pp |
| Middle | 45/233 (19.3%) | 43/242 (17.8%) | -1.86 pp | [-8.37, +4.61] pp |
| Late | 35/307 (11.4%) | 38/313 (12.1%) | +1.56 pp | [-4.08, +7.29] pp |
| All | 148/941 (15.7%) | 136/952 (14.3%) | -1.45 pp | [-4.05, +1.24] pp |

This is a posthoc mechanism diagnostic over a historical panel, not a preregistered strength endpoint. The early-phase association is a promising lead, not proof that depth-2 caused weaker racks or that a rack-retention adjustment would improve wins. M1132 should test whether selected plays actually leave lower-value racks in those positions, relative to available legal alternatives and the control arm.

Runtime was 111.73 s using Python move generation. No production sources/defaults or seeds changed. Artifacts: `M1131_matched_rack_bingo_phase_diagnostic.py` and `M1131_matched_rack_bingo_phase_results.json`.
