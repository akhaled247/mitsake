# M667 split-stream amendment (before collection)

**Date:** 2026-11-16, before seed reservation, source freeze, collection, or label scoring.

The initial scorer design read one combined turn file while evaluating development, which would parse held-out action and rack telemetry even if it emitted only development metrics. A combined panel would also expose held-out game outcomes. Collection therefore writes physically separate development and held-out turn streams and game panels. The scorer accepts only the files assigned to its requested stage, and validates those files against the corresponding frozen manifest hashes and seed/index range. The development run does not open the held-out turn stream or panel.

This is a data-access and leakage-control repair. It does not change the hypothesis, Macondo opponent, game/search configuration, action filter, model grid, prior, baseline, metric, support floor, bootstrap procedure, statistical gates, seed IDs, one-attempt rule, or compute limit. Development remains the sole diagnostic stage; the held-out stream is scored once only after source freeze and development disposition. Any collection or integrity failure retires the full reserved block.

The split-stream design is implemented in `mitsake/scripts/m667_collect.py` and `mitsake/scripts/m667_score.py`; the final source/runtime freeze hashes these files before collection.

The collector follows the harness's fixed game-index seat assignment (search starts on even indices, Macondo on odd indices). Each unique seed is played once; there is no paired same-seed seat swap or rack-preserving swap. This clarifies the preregistration's “no seat swaps” wording without changing the sample or opponent.
