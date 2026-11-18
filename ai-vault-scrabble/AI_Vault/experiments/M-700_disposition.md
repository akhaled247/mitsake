# M700 disposition: broad candidate support failed compute-feasibility before strength testing

**Date:** 2026-11-17. **Primary family:** Root candidate generation and action support (family streak 1 after M698-M699 Search=2). **Disposition:** stop before Macondo collection; competitive-strength hypothesis untested.

## What was tested

M700 asked whether a broader mix of static-equity and immediate-score root actions can improve play against NWL23 Macondo at comparable compute. The initial pool (`equity4_score8`) deduplicated heavily, giving 8-12 candidates and 16-24 full trials versus 24 in the 6x4 control. Six fresh no-seed roots established that the unfilled pool was not compute-matched. Amendment 01 added exact fill-to-12 candidate support.

The fill-to-12 treatment completed the same 24 full depth-2 trial calls as control on six local roots, but consumed 3.54x the warmed aggregate wall time (4,139.7ms vs 1,170.0ms). Amendment 02 tried a 6x16 narrow-support control against 12x2 treatment; while five warmed roots had similar aggregate wall, a separate registered-cap fixture completed only 41/96 control trials and exceeded its 6,000ms cap at 8,068ms. Therefore this calibration was not feasible across positions. A smaller fixed-eight treatment (4 equity + 4 score, fill to 8; 8x3) still took 3.54x control wall on the five warmed roots with the same 24 calls. Amendment 03 stops the external panel rather than silently treating rollout count as compute parity.

Both native arms returned legal actions on tested roots. Focused retry1 tests passed 3/3; `cargo check` passed. The first Tier 1 run failed closed on the 6x16 cap fixture and remains archived. Full Rust unit tests were attempted; after compilation the run stalled on an existing `streaming_softmax_matches_full_support_probabilities` test and was interrupted. No Macondo seeds were reserved or used. Proposed 20296458-20296497 are retired unused; next fresh seed remains 20296458.

## Interpretation

M700 found a measurement failure with direct algorithmic implications: one depth-2 rollout call is not a stable unit of work across candidate actions. The broader or score-oriented action sets can produce substantially more expensive reply-search paths. We do not know whether this is caused by reply branching, candidate ordering, cache behavior, or another interaction; root-level diagnostics did not isolate per-candidate cost. No evidence for or against the strategic value of broader support was obtained. No Macondo strength result, champion/default change, EX-182 change, or promotion claim.

Preserve the code variants, failed and passing Tier 1 artifacts, and local work table. Do not repeat static width/trial ratios unchanged. The next slate should include a cost-aware compute-allocation mechanism and alternatives from distinct families. Full diagnostic data: `M-700_local_compute_feasibility.json`; source-policy corrections: preregistration amendments 01-03.
