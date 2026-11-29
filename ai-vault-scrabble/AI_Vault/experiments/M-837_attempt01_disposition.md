# M837 attempt 01: cohort retired at serialized action identity check

Attempt 01 captured six eligible local roots from seeds 8370101-8370106 and generated the registered independent risk/selection/holdout world sets. During value-free evaluation setup, the Python candidate-order check compared in-memory tuples with JSON-decoded lists and raised `RuntimeError: M837 Python P24 identity drift` on the first root.

The stop occurred before any depth-two native value call, progress metric, selection, or treatment comparison. All seeds in the registered 8370101-8370200 frame are retired under the first-failure rule; preserve `M-837_positions.json` and do not reuse its roots or worlds. This is an implementation/integrity failure, not a strategic result.

Diagnosis compared the serialized and in-memory forms only: the first action matched semantically (`('play', ((7, 0, 'Q', False),), ())` versus its JSON array encoding), confirming a representation-type check defect. Amendment 02 canonicalizes identities before comparison and assigns a completely fresh local frame, 8370201-8370300. The hypothesis, action ranking, values, gates, and runtime limits remain unchanged.
