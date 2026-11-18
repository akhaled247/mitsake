# M664 selected-action outcome prediction results

**Status:** PREDICTIVE_GATE_FAILED  
**Interpretation:** held-out logged-action prediction only; no Scrabble strength inference.

The treatment-minus-baseline comparison is reported as baseline NLL minus treatment NLL, so positive favors the factorized model. Across 300 test games and 6901 logged decisions, the game-weighted improvement was **+0.01412 nats/decision**, with paired game-cluster bootstrap 95% interval **[+0.00250, +0.02535]**. The preregistered NLL gate requires a point estimate >= +0.02 and lower endpoint > 0; it failed. The overall adequacy gate also requires peak inference memory below 1 GiB; it failed.

Baseline/model game-weighted NLL: 0.51437 / 0.50025. Game-weighted accuracy: 0.7468 / 0.7541. Brier score: 0.33601 / 0.32439.

Observed-action inference p95/max was 5.568/21.403ms; process peak memory was 852164608 bytes. The fitted target is the realized terminal outcome of a logged action. It does not estimate counterfactual values for unplayed legal actions, and passing does not authorize a default or champion change. A separate fresh, compute-matched competitive experiment is required for any strength claim.

Machine-readable artifact: `M-664_test_analysis.json`.

## Report correction

The renderer's statement that the memory gate failed is incorrect: the machine-readable result shows **memory gate passed** at 852,164,608 bytes (<=1 GiB). The overall gate failed only because +0.01412 NLL improvement missed the preregistered +0.02 point threshold, even though the 95% lower endpoint was positive. See [`M-664_report_correction.md`](M-664_report_correction.md). The frozen JSON is authoritative.
