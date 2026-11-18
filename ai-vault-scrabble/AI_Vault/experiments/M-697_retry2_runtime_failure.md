# M697 retry 2: support contraction did not clear the hard latency gate

Retry 2 used fresh source frames **6974001-6974500** (development) and **6975001-6975500** (heldout). The corrected collector again passed exact registered phase quotas: 40 development states and 60 heldout states, attempting 49 and 75 source seeds respectively; collection took 178.55 seconds. It generated 200 paired observations with separate development/heldout label files.

The exact zero-likelihood rack-support contraction passed Tier 1 and its deterministic fixture, but the first development posterior still took **2,931.77ms**, exceeding the frozen **2,000ms** hard cap. The predictor stopped before producing a completion manifest. Retire both retry-2 blocks in full. Archive all state/action data, private labels, and partial prediction output; do not inspect labels, resume predictions, or score either split. No predictive/calibration or strength inference.

This falsifies the claim that support contraction alone makes the current repeated-temperature likelihood path feasible on the registered state generator. It does not falsify exact joint rack/style calibration. The next mechanism experiment is to calculate both registered softmax temperatures over one shared super-rack traversal while evaluating each legal candidate once. See amendment 08.
