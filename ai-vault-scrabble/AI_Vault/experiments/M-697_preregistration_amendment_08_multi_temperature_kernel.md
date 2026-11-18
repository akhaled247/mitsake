# M697 preregistration amendment 08: shared multi-temperature likelihood kernel

**Date:** 2026-11-17. **Timing:** after retry 2 failed the registered hard latency gate and before implementing/evaluating a new native kernel or using further seeds.

## Mechanism and prediction

The current predictor invokes the shared-super-rack legal-move/equity traversal separately for T4 and T8. For the same board, candidate racks, and observed play, the legal union and each rack/play equity are identical across temperatures. Add a native multi-temperature kernel that traverses the shared super-rack once, evaluates each supported rack/play pair once, and accumulates numerically stable softmax denominators for all requested temperatures in that traversal.

The exact outputs must match the existing one-temperature native function for every rack and temperature within absolute probability error 1e-12, including zero-support racks and legal-action counts. Falsify correctness on any mismatch. Predict fewer repeated traversals and lower wall time; this does not change the Bayesian model, actions, prior, metrics, or registered caps. Development must still meet the original hard 2,000ms per observation, at least 90% <=1,200ms, and coverage/integrity gates before heldout prediction. Any miss retires the full new seed frames.

Retry-2 blocks **6974001-6974500** and **6975001-6975500** are retired; their public rows, action streams, heldout labels, and partial prediction output are archived and excluded. Do not inspect or reuse their labels or outcomes. After native parity and independent-fixture timing checks, assign fresh retry-3 frames: development **6976001-6976500**, heldout **6977001-6977500**. Preserve quotas and all original registered statistical and runtime criteria. The retry-3 freeze must include the compiled native binary, Rust sources, Python bridge, fixtures, all protocol amendments, runtime, and lexicon before data collection.
