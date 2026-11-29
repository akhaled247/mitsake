# Cost-aware successive halving source note (2026-11-20)

**Primary paper:** Zitian Li and Wang Chi Cheung, ?Best Arm Identification with Resource Constraints,? AISTATS 2024, PMLR 238:253?261. https://proceedings.mlr.press/v238/li24c.html ; PDF https://proceedings.mlr.press/v238/li24c/li24c.pdf

**Mechanism:** SH-RR splits a finite resource budget across successive-halving phases, samples active arms round-robin until the phase ration is exhausted, then eliminates half using empirical reward. It models each pull as a reward plus one or more resource consumptions, allowing stochastic and correlated consumption, and derives finite-budget best-arm identification bounds. The analysis assumes bounded resource consumption and a unique best arm.

**Original evaluation:** synthetic BAI instances (including 256 arms and one/two resources) plus classification model-selection datasets; 1000 simulation trials for the synthetic comparisons. It is not evaluated on Scrabble or parallel game-search workers.

**Potential transfer:** estimate per-root rollout reward and work jointly; ration an elapsed-compute budget across elimination phases. Preserve expected move value as the target. Reward-per-cost selection would change the objective and is not implied by SH-RR. Common-world correlations among Scrabble roots and concurrent wall-time/resource coupling need separate treatment. M765 first measures per-root costs and their relationship to paired-halving visitation; implementation is conditional on that mechanism.

**Implementation/source provenance:** authors' numeric experiment repository linked from PMLR: https://github.com/lzt68/BAI-Resource-Constraint-AISTATS2024-Camera-Ready (main branch, checked 2026-11-20). GitHub metadata declares MIT license. No source code copied; paper algorithm is being translated as an experiment hypothesis with attribution.
