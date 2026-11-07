# M-298 survey — supervised move ranking and data feasibility

## Mechanism

The next distinct research direction is a learned move ranker. Agarwal's Scrabble thesis trained a pairwise network to imitate a simulation player's candidate ordering, then explored a raw-board representation with the resulting board and static move features. The raw-board approach reported 85.4% validation accuracy, while feature-only ranking stayed near its 73% baseline and earlier feature optimization did not produce a win-rate gain. The thesis identifies overfitting and incomplete use of pairwise comparisons as limitations; it proposes LambdaRank-style use of all pair comparisons and additional demonstrations on newly visited boards as future work. These are candidate mechanisms, not evidence that a learned evaluator will improve Mitsake.

Primary source: Agarwal, [*Evaluation Function Approximation for Scrabble*](https://arxiv.org/abs/1901.08728), especially the pairwise ranking and raw-board sections. Scrabble-specific Q-learning is a possible later path, but its student-project results use a different engine and do not test against Macondo; see Jiang, Du, and Masling, [*Learning a Reward Function for Scrabble Using Q-Learning*](https://web.stanford.edu/class/aa228/reports/2019/final41.pdf). The project-owned research workflow and hidden-information boundaries are in [`rl_tasks/README.md`](../../../rl_tasks/README.md) and [`rl_tasks/TASKS.md`](../../../rl_tasks/TASKS.md).

## Local data audit

The new standard-library audit tool is `mitsake/scripts/rl_data_audit.py`; its frozen inventory is [`M-298_data_audit.json`](M-298_data_audit.json). It hashes each source, counts candidate snapshots and game groups, distinguishes static-equity candidate fields from actual teacher values, and flags concealed-rack or future-bag fields. The audit found no forbidden hidden fields in the selected sources.

| Source | Rows | Candidate snapshots | Unique seeds / games | Use |
|---|---:|---:|---:|---|
| M-149 smoke | 1 | 1 | 1 | Schema only; overlaps later harvests |
| M-191 smoke | 3 | 3 | 1 | Schema only; overlaps later harvests |
| M-198 late batch | 12 | 12 | 3 | Schema/feature inspection; seeds overlap other harvests |
| M-207 train | 46 | 46 | 4 | Candidate for training only; 44 observed replies; not an independent evaluation set |
| EX-263 live telemetry | 120 | 0 | 5 | Training-label feasibility only; board/action/reply transitions, no candidate list or own rack identities |
| EX-264 live reply exposure | 516 | 0 | 20 | Excluded from tuning/confirmation; observational outcomes remain unavailable for this model |

Across the candidate-harvest artifacts there are only five unique seeds, with overlapping smoke/batch rows. The stored candidate values are static score-plus-equity snapshots; no candidate has a high-compute teacher value, rollout mean, or independent teacher rank. The chosen action came from the same 1,200ms Mitsake court that generated the positions. Its choice is an imitation target, not an independent quality label. The small number of seed groups cannot support a credible train/validation/test split, and EX-263 lacks the rack state needed to regenerate candidate actions. Training a ranker now would mostly teach it to reproduce static equity or a noisy self-imitation target.

## Decision and next package

Do not fit a model or run a strength panel from this data. The new audit utility and its tests implement the data-integrity part of the learned-evaluator work, but the data gate fails. M-299 should collect fresh public-state candidate/ranking examples with a frozen Rust teacher and a recorded teacher budget, keeping every complete seed/game in one split. The collector must store candidate feature inputs and teacher ordering/value only; it must not export opponent-rack identities or future bag order. Use EX-264 only as unavailable observational evidence, not a training or validation target.

Before M-299 code or model-training panels, register the collection block and any separate held-out screen block. Keep collection seeds, model validation groups, exploration-panel seeds, and later EX-182 promotion seeds disjoint. Use a compact ranker only if grouped held-out ranking regret improves over static equity and the model's inference cost fits the chosen compute budget. A held-out panel remains required before strength claims.

The post-EX-239 exploration policy applies: integrated packages, up to 6,000ms per Mitsake decision, no more than 8 hours per hypothesis, screens up to 2 hours, and justified paired exploration confirms up to 4 hours. Formal rung promotion stays frozen on EX-182.
