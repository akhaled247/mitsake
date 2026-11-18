# M700 preregistration amendment 03: stop the compute-matched strength panel before seed use

**Date:** 2026-11-17. No Macondo source seeds were reserved or used.

## New feasibility finding

The amendment-02 6x16 control was tested on its frozen no-seed native fixture. It completed only 41 of 96 depth-2 trials before the 6,000ms cap and reported 8,068ms full decision wall, with fallback activity. The control therefore failed the existing per-decision resource envelope; the test script failed closed and preserved this result in `M-700_tier1_results.json` and its log. It cannot be used as the compute-matched control under the registered cap.

An outcome-free local pilot of 6x4 equity versus 8x3 `equity4_score4_fill8` completed all 24 trials in each arm on six fresh random-play roots, with no cap hits/fallbacks and legal root actions. On five warmed roots, summed control decision time was 1,170.0ms versus treatment 4,139.7ms (3.54x); including the first root's initialization timing, the ratio was 1.85x. Thus even a fixed eight-action score/equity pool is not compute-matched by equal rollout-call count. The likely mechanism is action-dependent cost in depth-2 reply generation; this remains an explanation to test, not a proven cause.

## Disposition

Stop M700 before external collection. Do not reserve proposed seeds 20296458-20296497. The broad-support implementation passed deterministic pool selection and the native moves were legal, but no fair compute-matched comparison was achieved inside the frozen per-decision cap. The competitive-strength hypothesis remains **untested**; there is no Macondo strength result. Do not attempt a third hand-tuned width/trial ratio on these local roots or claim that equal calls are equal compute.

Retire the M700 proposed seed frame unused; next fresh Macondo seed remains 20296458. Preserve both preregistration failures and all code/tests as feasibility evidence. No default, champion, benchmark, EX-182, or promotion change. This is a protocol/feasibility disposition, not evidence against the strategic value of broad support.

## Scientific follow-up

The main reusable result is that candidate-trial counts are a poor cost proxy when root action choice changes opponent reply complexity. The next substantive slate should include a distinct Compute-allocation hypothesis that predicts action-specific rollout cost and allocates a fixed wall budget across candidates, plus alternatives from Belief state and Opponent reply policy. Freeze a new mechanism before data; do not reopen M700 outcomes or repeat its static width/trial ratios unchanged.
