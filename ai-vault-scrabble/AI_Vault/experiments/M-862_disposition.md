# M862 disposition: stopped before the runner

**Outcome: no algorithm result.** The final permitted focused test attempt under freeze v03 failed before the runner. No discovery or confirmation stream was consumed, so there is no evidence for or against paired SR-MCTS.

## Preserved execution record

- v01 was frozen but never executed after source review found missing independent marginal-support checks.
- v02 tests returned 3 passed / 1 failed: `srmcts` reported an empty active-subtree minimum after whole-subtree elimination. The runner did not start.
- Amendment 02 fixed diagnostic aggregation and retired the unused v02 labels. v03 tests returned 4 passed / 1 failed in 1.210 s. In the deterministic reference fixture, action, per-leaf counts, and elimination sequence matched the independent reference. The added diagnostic assertion compared accumulated float `0.2000000000000001` to literal `0.2` with exact equality. Per the frozen final-attempt rule, M862 stops here; no tolerance repair, replay, or runner.
- The runner and all registered streams remain unexecuted. Test-only labels 8629001/8629002 are not part of the runner frame. The unused registered labels 8620001-8620256 and 86210001-86210256 are retired and must not be reused.

## Classification and interpretation

This is a test implementation's numerical assertion defect after the core deterministic SR-MCTS behavior matched its separate reference. The preregistered correctness suite did not pass, so no algorithmic gate is adjudicated and no result is promoted. The paired-world treatment remains untested. Do not infer anything from the paper's independent-leaf theorem about Scrabble or correlated returns.

Keep the code and all v01-v03 freezes as recoverable research artifacts, not production code. Champion/defaults remain unchanged; M794 is the latest valid competitive screen. M861 remains a finite POMCP mechanism pass with no Scrabble transfer.

## Continuation

Move to a new family slate rather than repairing/replaying M862. The strongest current empirical anomaly is M861's noisy root-value bias and large root-visit variation. A fresh evaluation-focused experiment can test whether held-out cross-fitted evaluation of frozen continuation policies reduces root recommendation error at equal simulator calls. Use a new tree, exact independent oracle, fresh seed block, and preregistered numeric tolerances before implementation.
