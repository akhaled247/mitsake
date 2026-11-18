# M730 external research audit

**Audit date:** 2026-11-17. This audit records mechanism transfer only; it does not validate M730's Scrabble hypothesis.

## MAP-Elites

- **Primary source:** Mouret & Clune, “Illuminating search spaces by mapping elites,” arXiv:1504.04909 (2015), [paper](https://arxiv.org/abs/1504.04909).
- **Mechanism:** evaluate candidates for objective quality and behavioral descriptors; maintain an archive indexed by descriptor cells; retain the highest-quality candidate per cell. Archive coverage retains distinct stepping stones and exposes quality/diversity tradeoffs.
- **Assumptions:** descriptors capture useful behavioral distinctions; a cell's quality ranking is meaningful; variation can move between useful regions. Descriptor design and evaluation noise can make archive contents misleading.
- **Original setting:** quality-diversity search across artificial-life and optimization examples; it does not establish benefits for Scrabble action ranking.
- **Transfer:** descriptor cells encode a symbolic program's separate regret behavior in high-bag and low-bag roots. Overall development regret is still the fitness, while per-phase deltas set cell membership. The experiment measures cell coverage and heldout generalization. The equal-budget scalar GP control tests whether archive diversity contributes beyond objective-directed evolution.
- **Smallest useful test:** deterministic grammar and identical evaluation budget, first on frozen support and root labels, before any engine integration.
- **Falsifiable prediction:** QD lowers heldout regret against equity by the preregistered margin and is no more than 0.25 points/root worse than scalar GP; a QD superiority claim additionally requires its paired interval against GP to clear zero.
- **License/provenance:** paper's algorithmic description informs design. No paper implementation/code copied; citation retained.

## FunSearch

- **Primary source:** Romera-Paredes et al., “Mathematical discoveries from program search with large language models,” *Nature* 625, 468–475 (2024), [paper](https://www.nature.com/articles/s41586-023-06924-6); authors' implementation [repository](https://github.com/google-deepmind/funsearch).
- **Mechanism:** an evaluator scores executable candidate programs; evolutionary sampling keeps a population of programs, favors high performers, and uses island-based diversity to reduce premature convergence. A fixed program skeleton and isolated editable function can focus the search.
- **Assumptions:** fast, informative, deterministic evaluation; candidate code can be safely executed; a useful search seed/representation; for the published proposal mechanism, access to model inference.
- **Original setting:** cap-set constructions and online bin packing; those results do not transfer empirically to Scrabble. M730 avoids model proposals to obey the single-agent/no-additional-inference rule and instead uses bounded safe expression trees with deterministic mutation/crossover.
- **Transfer:** search programs that map legal action features to a ranking score, evaluated against frozen depth-2 common-world labels. This is an offline value approximation, not direct game search.
- **Smallest useful test:** compare QD against equal-budget scalar GP and equity on game-split heldout roots.
- **Falsifiable prediction:** registered regret and QD-vs-GP criteria in M730 preregistration.
- **License/provenance:** repository code is not copied. Repository license must be reviewed before any future code transfer; none is planned.

## Macondo

- **Primary sources:** [Macondo project](https://github.com/domino14/macondo) and [documented search overview](https://domino14.github.io/macondo/howitworks.html). Historical project records pin the competitive harness to Macondo v0.13.9; this M730 diagnostic does not run Macondo.
- **Mechanism:** public documentation describes a truncated Monte Carlo lookahead that samples continuations and tabulates move outcomes, alongside exhaustive leave values and GADDAG move generation.
- **Assumptions/setting:** the documentation describes Macondo's architecture and intended engine behavior; it is not a source for M730's local depth-2 value validity or for current competitive strength.
- **Transfer:** using a fixed, common-world Monte Carlo action-value target reflects a family of evaluation signals used by competitive Scrabble engines. M730's native depth-2 response model is only a diagnostic proxy and may not equal Macondo's rollout target.
- **Smallest useful test:** fixed support, common worlds, same reference for all rankers, separate source games in development and heldout.
- **Falsifiable prediction:** as preregistered; a negative/inconclusive result closes this transfer attempt without tuning on heldout.
- **License/provenance:** no source copied. Any later source-level transfer requires pin/commit audit and license review.

## Quackle

- **Primary source:** [Quackle move representation and comparator](https://github.com/quackle/quackle/blob/master/move.h); a `Move` stores score, equity and win estimates, and `MoveList` supports sorting by equity, score, or win.
- **Mechanism:** represent multiple move-quality signals and sort legal actions by a selected estimate; this corroborates the conventional separation between action generation and ranking.
- **Assumptions/setting:** this source file documents representation and ordering, not a complete competitive policy or proof that learned symbolic rankers help.
- **Transfer:** M730 fixes the support by static equity and tests a learned/symbolic ranker as an offline replacement scorer, thereby isolating scoring from move generation.
- **Smallest useful test:** hold legal support constant across all rankers; report support regret limits separately.
- **Falsifiable prediction:** registered heldout action regret falls on fresh roots.
- **License/provenance:** no code copied. Any future use requires checking the current repository license and preserving required notices.

## Synthesis and provenance

These sources support testing a diversity-preserving program archive with an efficient evaluator, and they motivate a fixed-support ranking diagnostic. They do not establish that the chosen descriptor, labels, or candidate grammar are useful. No external source code, weights, or additional model inference is used. Primary-family assignment remains Evaluation/utility/learned value models; evolutionary program search is secondary.
