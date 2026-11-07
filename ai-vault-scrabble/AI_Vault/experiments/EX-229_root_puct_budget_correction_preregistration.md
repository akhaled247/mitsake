# EX-229 preregistration: root PUCT with a hard 96 rollout budget

## Context and correction

EX-228's root PUCT implementation was tested with `equity_score_union`, which can produce more than 12 candidates. The frozen 96 rollout limit was therefore exceeded: matching screen timelines observed 112 or more candidate visits in decisions. EX-228 screen and confirm are implementation-invalid for the preregistered budget and cannot support a strength conclusion. Their seeds are consumed and will not be reused.

## Hypothesis

With exactly 12 shortlisted root actions and at most 96 depth-2 trials, prior-guided UCB allocation will improve spread against nested Macondo simming over the EX-182 uniform allocator.

## Single primary intervention

Keep the EX-182 lead court: Rust depth 2; 1,200 ms; 12 roots; eight trials per root as the budget unit; `equity_score_union`; uniform opponent rack; legacy transitions; spread objective; max-score reply; exact endgame threshold 6; score-sacrifice guard on. For PUCT only, sort the equity-score union by the existing candidate rank and truncate it to the first 12 before calculating priors, successors, or rollout allocation. Hard set total budget to `min(96, root_count * 8)`.

Freeze the selector constants and sequence from EX-228: static-equity prior `softmax((E-Emax)/20)`; one independent uniform-rack rollout per retained root in ranked order; then choose by `mean_spread + 25*prior*sqrt(N)/(1+visits)` until the hard budget or 1,200 ms cap; deterministic ties favor earlier rank; final action is highest observed mean spread followed by existing score-sacrifice guard. Do not change `c=25`, prior temperature 20, evaluator, candidate generator, or any other policy.

## Seeds and gates

- Seeds were registered before this preregistration and implementation: screen `20264106–20264110`; eligible confirm `20264106–20264125`; hasty-cgp guardrail `20264126–20264130`.
- Full pre-change and post-change pytest; release Rust build before the post-change gate. No strength panel concurrent with pytest.
- Crushed screen: mean spread `<= -40` or score rate `<= .15`; otherwise run the full 20-game confirm on the registered block.
- Clear requires confirm mean spread `>= +8` and 95% CI lower bound `> 0`. Significant loss is mean `<= -8` and CI upper `< 0`. Ambiguous does not advance.
- Report per-decision candidate visits and verify no decision exceeds 96; report trial and cap diagnostics, all matching timelines, exact CLI, JSON git revision, dirty-tree status, and loss patterns.

## Provenance

Algorithmic transfer only from Kocsis and Szepesvári, [*Bandit Based Monte-Carlo Planning*](https://aima.eecs.berkeley.edu/~russell/classes/cs294/s11/readings/Kocsis%2BSzepesvari%3A2006.pdf), and Silver et al., [*Mastering the Game of Go with Deep Neural Networks and Tree Search*](https://research.google/pubs/mastering-the-game-of-go-with-deep-neural-networks-and-tree-search/). No source code or game data copied.
