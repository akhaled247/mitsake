# M1282: depth1 sampling vs evaluator-bias decomposition

## Question and data firewall

On public M1272 raw-arm decisions from 12 source clusters disjoint from M1280, separate finite-four-sample choice noise from disagreement between production depth1 utility and the paired depth2 legacy reference. Also record whether the score-sacrifice guard changes choices and whether either reference prefers a root outside equity-six. Use raw decision telemetry only; do not read M1272 match outcomes, M1253 outcomes, or any hidden racks.

## Frozen cohort and computation

Select four early (bag >=45), four middle (20–44), and four late (7–19) play decisions by nearest bag count to 65/32/13, using source clusters not selected in M1280. For each view, use the production equity-six and the union with immediate-score-six. Generate 32 fresh shared unseen-rack samples under seed namespace 128209041. Compute each root's production depth1 legacy value on every shared rack and its depth2 legacy value on the same rack. Run 16 independent production 6x4 choices with score-sacrifice override off and 16 with it on, both at a 2,000ms request and 20ms reserve. Separately emulate 16 four-trial choices by drawing four independent worlds per root from the 32-world matrix.

## Estimands

Report (a) independent-four-trial selection regret against the 32-world depth1 value-best root, (b) regret of the full-32 depth1-best root against depth2 reference, (c) action-gap correlation and best-root agreement between the two reference matrices, (d) outside-equity-six best-root counts, (e) actual repeated-choice distributions and override-on/off action changes, and (f) elapsed decision time. Bootstrap per-view means over 12 source clusters, 20,000 draws, fixed seed 128209042. These are policy-dependent proxy diagnostics only; they cannot establish better W/D/L or justify a source/default change.

## Integrity

Record source and runner hashes, selected cluster IDs, all world seeds, root identities, paired matrices, decision times, and completion status. Smoke separately on one excluded namespace before the registered data. No match seed is reserved or consumed. No outcome-based stopping or post-result threshold changes.
