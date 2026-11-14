# M597 divergence audit: why adaptive E4+S8 trails the union

**Date:** 2026-11-14. No implementation or strength claim is made by this memo. M597 is a five-pair mechanism screen.

## Evidence entering the cycle

M595's adaptive E4+S8 passed the absolute EX-182 rung gate (+58.4, 95% CI [+11.33,+105.47]), but its same-seed paired mean versus union was -26.85 (descriptive only). M596 independently failed to show relative superiority: paired mean -40.30, t95 [-92.39,+11.79], inconclusive. Its post-hoc work audit measured 87.98 versus 129.24 full depth-2 trials/decision and 643 versus 783 decision-weighted search ms. The adaptive treatment's 235 available budget records requested 97.76 calls and completed 94.35 on average; 31 hit the cap. Its median/p90 record time was 628/1249ms. Control did not emit per-root records. These observations suggest underfilled search, but do not prove this caused either spread result.

## Independent sequential perspectives

### A. First-principles theorist

At a move, the engine chooses one root action to maximize expected terminal spread under hidden rack and draw uncertainty. The relevant search objective is terminal simple regret, subject to a per-decision rollout-time budget. A fixed count of 96 root trials assumes that trial count is a useful proxy for compute and that the chosen count fully spends the available decision budget. M596 weakens the latter assumption. Candidate-action count and per-trial cost vary by position.

### B. Adversarial critic

Two distinct causes can make E4+S8 lose relative ground: (1) E4+S8 removes roots present in the union; (2) a fixed 96-call request returns early while usable rollout time remains. M596's limited records support the second as a throughput concern but do not identify root identities or reference values. M588's higher Macondo-action coverage did not establish that the added score roots have good Mitsake continuation values. A cap-filling policy could spend extra compute refining bad roots and still worsen choices. A 5-game panel cannot establish strength.

### C. Cross-domain researcher

Kaufmann & Koolen (NeurIPS 2017; [R-60](https://proceedings.neurips.cc/paper_files/paper/2017/file/a6d259bfbfa2062843ef543e21d7ec8e-Paper.pdf)) cast root selection as best-arm identification with confidence-aware max/min tree summaries, but their guarantees assume bounded i.i.d. stochastic leaf oracles; Mitsake's hidden-rack, nested trial values do not automatically satisfy that model. Sagers et al. ([R-61](https://arxiv.org/abs/2411.07171)) propose anytime sequential halving for arbitrary stopping. Li & Cheung ([R-62](https://proceedings.mlr.press/v238/li24c/li24c.pdf)) explicitly model resource-consuming arm pulls. Transferable lesson: stop rules should follow compute actually spent, and trial counts can hide heterogeneous costs. Their elimination or resource-allocation algorithms are not copied.

### D. Algorithm inventor

Test an anytime, non-eliminating allocator: keep the E4+S8 set and order unchanged; execute complete balanced passes over all roots while the existing EX-182 rollout cap has time; stop at the first pre-trial deadline check; record actual visit count per root and divide each root's accumulated value by its actual completed count. This isolates budget utilization from shortlist design and avoids claiming confidence-based pruning without calibrated bounds. The final partial pass may leave visit counts differing by at most one.

### E. Experimental scientist

First test the mechanism on fresh paired seeds with three arms: current union, fixed-96 E4+S8, and balanced cap-fill E4+S8. Freeze source/build and root-order parity before collection. Mechanism advancement requires at least 20% more completed full depth-2 trials per decision and at least 15% higher mean search time than fixed-96, with root visit-count range <=1 at ordinary stopping and no integrity failure. Outcomes are only a harmfulness screen; any strength claim requires a separate fresh 20-pair comparison with a preregistered paired CI.

### F. Performance engineer

The native depth-2 loop already checks the rollout cap between candidate evaluations, but its final decision means currently use the planned allocation vector. A cap-fill mode must maintain actual per-root completed counts, preserve a completed legal incumbent, avoid post-cap fallback work, and emit enough telemetry to verify work and fairness. Do not treat root calls or trials as equal wall-time units.

## Historical approaches not to repeat unchanged

- EX-272 WU-UCT and EX-273 Top-Two Thompson used fixed job budgets; both failed their compute-match/feasibility criteria, and the corrected EX-272 screen was harmful. Their fixed-budget schedulers do not test deadline-filling balanced passes.
- EX-209/214/228/229/260 and EX-266/273 already cover sequential halving, Stop99, PUCT/UCB-V, Gumbel, and Top-Two root allocation; do not rerun them as fresh ideas.
- M-516/M-517 paired-world response racing concerns inner reply-candidate evaluation and lost most of the full-search throughput; it is not evidence for or against this root-budget mechanism.
- M595/M596 are complete and must not be reused as confirmation data.

## Selected falsifiable hypothesis

Under the unchanged 1200ms EX-182 rollout cap, balanced cap-fill E4+S8 will complete >=20% more full depth-2 evaluations and use >=15% more mean search time than fixed-96 E4+S8, without unbalanced root visitation or integrity failures. If this mechanism gate fails, stop the branch. If it passes and the 5-pair screen is not clearly harmful under its frozen rule, proceed to a separate fresh 20-pair relative-strength confirm. No champion/default change follows M597.
