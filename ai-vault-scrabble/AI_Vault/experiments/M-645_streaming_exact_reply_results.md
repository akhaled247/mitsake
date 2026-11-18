# M645 streaming exact reply audit

**Disposition: correctness gate failed; runtime gate not evaluated.** M643's candidate-support hypothesis remains unadjudicated.

The frozen run completed five fixtures with exact action/equity parity, then stopped on the sixth fixture (64510006) when the combined identity-and-value parity check failed. The remaining fixtures were not evaluated. Because the preregistered 12/12 correctness gate failed, the five observed speed ratios (1.49x, 1.84x, 1.65x, 1.54x, 1.70x) are partial operational measurements only; no runtime aggregate or gate decision is reported. All 12 fixture seeds are spent and retired. There was no retry or replacement.

Source inspection finds one plausible failure mechanism: `generate_plays_best_static_equity` updates its incumbent only when `static_equity > best_equity`, retaining the first traversal action on ties. The frozen Python reference selects by `(equity, score, tie_key)`. The runner did not disaggregate whether the fixture failure was an identity or value mismatch, and the failed fixture was not rerun; the tie explanation is therefore an unverified diagnosis, not a confirmed root cause.

The next research slate identified a cheaper exact paired metric for the still-open candidate-support question. For any common full-action reference value `U*`, treatment regret minus control regret is `(U* - best_treatment) - (U* - best_control) = best_control - best_treatment`. Thus M646 can preserve the primary preregistered paired endpoint and thresholds while evaluating only the union of the two shortlists. M646 uses fresh seeds and does not use M645 or M643 outcome values.

## Reproduction and artifacts

The frozen pipeline is `mitsake/scripts/m645_streaming_exact_reply_audit.py`; do not rerun it on the retired fixture block. The five-record partial output is preserved. Fixture SHA-256: `801250e99d91f111d16217ca0ebea58f03d159592b7c738a5cce3daa75524ef8`; implementation freeze: `60e9783d53b081e3e23467246dae75e31fe56c06be16c6e4d7d7e170b503e46e`; partial results: `d351f9438774b3d4a233e4b4b484ed622f2c7383a417ee0ee82f4eff2bbd520d`.
