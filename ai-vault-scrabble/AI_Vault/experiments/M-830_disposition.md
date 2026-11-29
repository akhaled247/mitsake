# M830 disposition: fixed-width Pareto support did not change selected moves

**Date:** 2026-11-22. **Family:** Root candidate generation and action support. **Status:** completed local mechanism diagnostic; advancement gate failed.

## Integrity and result

The corrected seed-free full-support preflight passed on a 32-legal-move fixture: native/Python full-order parity, equal 16-action support cardinality, legality, uniqueness, and deterministic treatment all passed. The focused candidate-pool/Rust-union tests had passed 28/28 before freeze. Six fresh reachable local NWL23 roots (two per legal-play stratum) completed with 256 common hidden-rack worlds each; 64 selected actions and 192 independent worlds evaluated them. Runtime was 188.8 seconds. No Macondo, official seed, cloud lexicon transfer, or competitive match was used.

Control support contained 14-19 unique actions; treatment matched each root's cardinality exactly. Support overlap ranged from 12 to 15 actions. Both procedures selected the **same action on all six roots**, confirmed by the post-run action-identity audit. Held-out value difference was 0.0 on every root; mean treatment-minus-control value was 0.0 and treatment won 0/6. The selection-time ratio median was 3.40x, although the treatment p95 was 39.8ms and below the absolute 100ms limit. The registered +1 point/4-of-6 advancement gate and <=1.25x relative selection-cost safeguard both failed.

## Interpretation

The three-objective Pareto support altered candidate membership but did not alter the move selected under the registered 64-world discovery budget on these roots, while increasing candidate preparation cost. Close this exact score/leave/exposure front-ordering treatment for the tested support width and M736 evaluator; do not tune on or reuse the cohort. This is not evidence that candidate support diversity cannot help in other settings, and it is not a strength comparison. The wider-support M821 result remains a separate directional signal, but its CPU cost was material.

## Reproduction and continuation

Check `M-830_manifest.json` and source freeze v05. Preserve source freeze versions 01-04 and amendments 01-03 as the audit trail for pre-capture harness corrections; the seed-free 24,874-move opening preflight was stopped for quadratic Pareto cost, before any game seed. The M829 capture-only frame is separately retired after a parity-helper truncation defect. No support result is inferred from M829. Champion/defaults unchanged. Continue with a different sampling/search mechanism rather than retrying this Pareto support rule unchanged.
