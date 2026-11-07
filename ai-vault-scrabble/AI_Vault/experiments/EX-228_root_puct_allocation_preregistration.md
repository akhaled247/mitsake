# EX-228 preregistration: root PUCT rollout allocation

## Hypothesis

Equal allocation of eight depth-2 trials to every shortlisted move wastes the fixed search cap on weak candidates. A prior-guided upper-confidence allocation will spend more of the same capped rollout budget on high-potential moves while retaining exploration, improving spread against nested Macondo simming.

## Single primary intervention

Add opt-in Rust `search_depth2_allocator=puct_root`. Keep the EX-182 lead court: Rust depth 2; cap 1,200 ms; 12 candidates; maximum total rollout budget 96 (`search_trials=8` × 12 candidates); `equity_score_union`; uniform opponent rack; legacy transitions; spread objective; max-score reply; exact threshold 6; score-sacrifice guard on. The PUCT allocator may assign more than eight visits to an individual candidate, while never exceeding 96 total.

Freeze the root selector:

1. For each of the 12 candidates, compute prior `P(a)=softmax((E(a)-Emax)/20)`, where `E` is static equity in points.
2. Give each candidate one independent uniform-rack depth-2 rollout in ranked candidate order.
3. Until 96 total rollouts or the 1,200 ms cap is reached, select the candidate maximizing `Q(a) + 25*P(a)*sqrt(N)/(1+n(a))`, where `Q(a)` is its running mean spread, `n(a)` its completed rollout count, and `N` total completed rollouts. Ties keep earlier candidate order.
4. Check the clock before each additional rollout and stop at the cap. A rollout already in progress may finish; its returned value is included. Final move is the candidate with highest observed mean spread, then existing candidate order and score-sacrifice guard.

No policy/evaluator changes, rack stratification, candidate/trial count changes, or cap changes. EX-209 sequential halving remains off.

## Panels and gates

- Fresh seeds were reserved first: screen `20264081–20264085`; eligible 20-game confirm `20264081–20264100`; hasty-cgp guardrail `20264101–20264105`.
- Pre-change and post-change full pytest from `mitsake`; release maturin build before post gate. Never run a strength panel concurrently with full pytest.
- Crushed screen: mean ≤−40 or score rate ≤.15; no confirm. Clear requires confirm mean ≥+8 and 95% CI lower >0. Significant loss: mean ≤−8 and CI upper <0; otherwise ambiguous.
- Record actual per-candidate visit distribution, full/fallback trials, cap-hit fraction, spread/CI, score rate, exact endgame diagnostics, JSON revision, dirty-tree state, exact CLI and complete matching timelines. Hasty guardrail is non-collapse diagnostic only.
- Timeout consumes the entire block. No seed reuse.

## Provenance

Kocsis and Szepesvári, [*Bandit Based Monte-Carlo Planning*](https://aima.eecs.berkeley.edu/~russell/classes/cs294/s11/readings/Kocsis%2BSzepesvari%3A2006.pdf); Silver et al., [*Mastering the Game of Go with Deep Neural Networks and Tree Search*](https://research.google/pubs/mastering-the-game-of-go-with-deep-neural-networks-and-tree-search/). Algorithmic transfer only; no source code or Go data copied.
