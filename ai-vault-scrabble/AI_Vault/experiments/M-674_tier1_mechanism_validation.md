# M674 Tier-1 synthetic mechanism validation

**Status:** local pure-selector validation passed; full native root adapter is implemented but no Macondo position has been evaluated. No seed has been reserved or used.

## Tested

- 12 actions x 3 models, 384 available shared-world blocks: exactly 1,152 evaluator calls were accounted; all actions were represented in the initial 8-world pilot; a clear robust winner was returned.
- Heterogeneous noisy near-contender matrix: the clear robust winner remained selected and extra blocks concentrated on the unresolved contender, not the clear loser.
- Zero-variance ties: stable action-ID tie break and exact block accounting.
- Lazy evaluator callback: only allocated action/world blocks invoke the evaluator; repeat calls produce identical action and allocation.
- Invalid support and insufficient pilot budget fail closed.
- Serializable root adapter compiles and uses identical root support/world prefixes and shared evaluator RNG streams across fixed and adaptive arms; its exact call totals are asserted at each root.

## Validation

From `C:\GitHub\scrabble\mitsake`:

```powershell
.\.venv\Scripts\python.exe -m pytest -q -o addopts= tests/test_robust_reply_racing.py
```

Result: **8 passed**. `py_compile` passed for `robust_reply_racing.py` and `robust_reply_racing_experiment.py`.

This is a mechanism/correctness gate only. The empirical uncertainty proxy is not a confidence bound, and no playing-strength or regret claim has been tested. Before collecting roots, complete the one-shot collection/evaluation scripts, freeze all sources and dependencies, reserve fresh seeds beginning at 20296208, and verify the source freeze.
