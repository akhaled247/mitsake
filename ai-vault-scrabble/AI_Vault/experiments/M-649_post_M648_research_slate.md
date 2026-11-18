# M649 research slate after M648

**Date:** 2026-11-15. M647/M648 were Compute-allocation experiments, so the family streak is 2. The next substantive hypothesis must change family.

| Candidate | Primary family | Evidence and falsifiable mechanism | Expected information / strength impact | Cost and uncertainty |
|---|---|---|---|---|
| A. Phase-conditioned stochastic opponent reply policy | Opponent action/reply policy | M632 and M638 supported phase-specific softmax reply temperatures for predicting Macondo actions; M641 independently supported leave-weighted action likelihood. Test whether modeling the opponent's likely reply distribution changes move choices and improves matched-budget Macondo results versus the existing max-score reply model. | High: moves from prediction evidence toward direct competitive strength evidence; potentially important for search calibration. | Medium-high; only a small number of action predictions may move decisions, and Macondo match variance is large. M639 integration was unadjudicated because the frozen helper collection timed out before treatment. |
| B. Persistent action-conditioned rack belief with calibrated likelihood | Belief state / hidden-information modeling | M641's action-likelihood effect replicated; M642's direct leave-weighted posterior transfer was inconclusive and missed its uniform guardrail. A history-aware transition model may capture information absent from a one-step coefficient. | High if it produces decision-relevant posterior changes. | High data/runtime cost; must avoid repeating M642's coefficient transfer and use fresh rack labels. |
| C. Two-step sampled continuation search with public-history information sets | Search structure and endgame solving | M646 found no immediate-reply advantage from the Pareto fringe; deeper continuation could reveal actions whose value appears only after the next draw and response. | Potentially high general strength impact. | Very high compute; prior exact shared-history tests had low completion. |

## Independent perspectives

- **First-principles:** A worst-case best-reply value can be too pessimistic when the opponent samples from a stable stochastic policy. Decision quality depends on the reply distribution, not only its maximum.
- **Adversarial critic:** The stochastic policy may create exploitation against the benchmark while weakening against stronger or unfamiliar opponents. Require a held-out Macondo strength court and a second opponent guardrail before considering any default change.
- **Cross-domain transfer:** Best-arm identification evidence did not improve action selection in M648; the next uncertainty is the opponent response model. The replicated action-likelihood softmax is a candidate behavioral model, but prediction accuracy alone cannot justify it for strategy.
- **Algorithm inventor:** Use the existing phase-conditioned stream reply (temperature 6 when the projected public bag is >=10, 4 below) and change only the opponent response kernel in the same depth-2 package. The gamma=1.25 parameter belongs to a distinct action-likelihood/rack-posterior path and is not part of this reply policy. No temperature search.
- **Experimental scientist:** Use a small fresh paired Macondo screen with equal per-decision clocks, common seeds, seat balance, frozen source/opponent hashes, timeout checks, and a predeclared continuation gate. Do not tune on the screen; confirm on new seeds only if it passes.
- **Performance engineer:** The stochastic reply path streams legal replies and avoids Python materialization. First verify frozen 1,200ms feasibility on current Rust runtime, then collect the paired panel under the established EX-182 court.

**Selection:** A, because it is the only slate item with replicated opponent-action prediction evidence and an existing implementation that can be tested directly against the authoritative strength court. This is a new family after Compute streak 2. A screen pass would authorize only fresh independent confirmation, not promotion.

## Source transfer

The concrete source mechanism is the project's own tested temperature-scaled softmax likelihood, not imported third-party code. The external Best Arm Identification paper is not used as evidence for this opponent model. M649 records the M632/M638/M641 results as predictive evidence only and treats strategic benefit as an untested hypothesis. See [M632 development results](M-632_development_results.md), [M638 early high-phase rack prediction results](M-638_early_high_phase_rack_posterior_results.md), and [M641 independent replication results](M-641_independent_replication_results.md).
