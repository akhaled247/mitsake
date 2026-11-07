# M-268 survey: lower-tail rollout selection for bingo-risk control

## Question and evidence

EX-252 completed zero PEG worlds and zero cross-world TT hits despite a 6,000 ms exploration budget, so the PEG-world/TT family is closed as a primary mechanism. Its five replay traces and four available control replays still show repeated high-scoring opponent moves, including opening plays `wINESOP`, `IROnWOOD`, `EPIGONI`, and `HONGIES`; several replays diverged from live panel outcomes, so these are qualitative position clues only.

The local ladder has already tested board-conditioned bingo strata (EX-234, ambiguous confirm at -29.8), bingo-stratified rack sampling (EX-226, crushed), a one-cycle bingo extension (EX-231, ambiguous confirm at -34.35), and an observed-play posterior alone (EX-222, ambiguous). EX-253 does not change the rack prior, add bingo strata, alter reply selection, or tune the EX-223 normal-CDF constants. It changes how the existing sampled candidate outcome distribution is summarized at the root.

## External mechanism

Conditional value at risk (CVaR) evaluates the mean of the lower tail of a return distribution instead of only its overall mean. Recent distributional MCTS research represents outcome distributions and selects by CVaR; its analysis also explains why a finite-support estimator must handle tail samples and fractional boundary mass explicitly. EX-253 adapts only that root summary to the existing depth-2 Scrabble trial outcomes; it is not the paper's CATSO/PATSO tree algorithm. [Trinh et al., *Beyond Expected Values: Risk-Sensitive Planning with Distributional Monte-Carlo Tree Search* (2026)](https://arxiv.org/abs/2610.23565); [Zhang, Ghosh & Lan, *Tail-Risk-Safe Monte Carlo Tree Search under PAC-Level Guarantees* (2025)](https://arxiv.org/abs/2508.05441).

The Scrabble-specific motivation is the hidden-rack decision problem: Richards and Amir describe using opponent-rack uncertainty to identify when a move could enable a bingo, while emphasizing that the move's consequences depend on what the opponent holds and how they choose. EX-253 does not copy their rack posterior. It tests whether the lower tail of Mitsake's existing randomized depth-2 returns can flag candidates with repeated adverse replies. [Richards & Amir, *Opponent Modeling in Scrabble*, IJCAI 2007](https://ijcai.org/proceedings/2007/239).

## Proposed package

Keep the existing Rust depth-2 movegen, uniform rack sampling, max-score reply, legacy rollout utility, and spread trial values. At the root, choose among candidates with at least 16 complete depth-2 samples using empirical lower-quartile CVaR: sort each candidate's completed sample values from low to high and average exactly the worst 25% of probability mass, including fractional weight on the boundary sample when needed. If fewer than two candidates meet the 16-sample minimum, use the current spread-mean selection for that decision. Exclude incomplete cap-fallback trials from the CVaR distribution. Keep the current score-sacrifice guard.

This is one root-selection intervention. The exploration court is Rust, depth 2, 6,000 ms, 12 candidates, 64 requested trials, `equity_score_union`, uniform racks, and the existing search/transition/reply settings. Control uses the same court and spread-mean selection. Formal promotion remains frozen to EX-182 at 1,200 ms; exploration cannot clear rung 13.

## Expected limitation and gates

The empirical lower tail is noisy when a candidate has few complete samples. The minimum of 16 complete samples gives at least four observations in the lower quartile; measure coverage and fallback decisions. A screen may proceed to exploration confirms only if it is not crushed and at least half of treatment search decisions have two or more CVaR-eligible candidates. Report mean spread and 95% CI as usual, plus CVaR activation, candidate sample counts, fallback decisions, cap hits, and loss replays. Do not treat a CVaR gain as a formal clear or tune alpha on the confirm seeds.

## Provenance

The source papers motivate the risk measure and finite-support handling. The per-move CVaR statistic and eligibility fallback are an independent Mitsake implementation. No external code or tables are copied. Seeds `20264901-20264935` were registered before this memo's preregistration and before implementation.
