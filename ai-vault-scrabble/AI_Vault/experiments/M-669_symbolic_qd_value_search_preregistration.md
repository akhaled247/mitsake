# M669 preregistration: symbolic quality-diversity search for endgame values

**Status:** preregistered before implementation and before collection.  
**Primary family:** Evaluation, utility, and learned value models.  
**Secondary family:** Other — evolutionary program search.  
**Streak:** first substantive Evaluation experiment after M667 Data; M668 was infrastructure-only.  
**Scope:** offline diagnostic; no engine integration, Macondo panel, strength claim, default, champion, or EX-182 change.

## Hypothesis

A compact symbolic evaluator evolved with a quality-diversity archive can lower exact root-action regret on held-out legal NWL23 near-endgame positions more than the current static equity evaluator. It may also outperform a single-objective genetic-programming control using the same expressions and program-evaluation budget by preserving complementary scoring behaviors.

The candidate programs predict terminal score difference for each legal root move from public state/action features. This is a diagnostic value model, not a deployable playing policy. Exact labels are computed for every legal root action from reachable bag-empty positions with at most six combined rack tiles.

## Competing explanations

1. **Useful nonlinear interactions:** score lead, leave value, tile burden, board openness, and opponent-rack features interact; symbolic programs discover patterns that the fixed linear-like equity score misses.
2. **No useful headroom:** the existing static equity is already adequate in this restricted regime, or the exact-label distribution is too narrow.
3. **Overfit / archive illusion:** the QD archive improves development error or descriptor coverage but does not improve held-out exact action regret.
4. **Representation failure:** the chosen compact feature set omits critical strategy, so neither evolutionary method improves.

## Cohort and split

- Generate deterministic local NWL23 Greedy-vs-Greedy games from seeds **66910001–66910200**, 100 development games followed by 100 held-out games. These are local diagnostic seeds, not Macondo benchmark seeds.
- Retain at most the first unfinished decision per game where the bag is empty and combined rack size is 2–6. Store the full reachable game state, legal action identities, and public descriptors. No position is selected by a move, heuristic score, or exact value.
- Freeze the complete state cohort and split by game seed before computing exact action labels. Development and held-out positions must be stored separately.
- Minimum feasibility: at least 25 distinct games in each split with one eligible state each. If this floor is missed, report stratum infeasibility; do not change seeds, filter, or minimum after collection.
- Exact-label the value of every legal play and pass using bag-empty minimax. Independently cross-check 10 preselected states against the separate recursive oracle; the 10 are chosen by seed order before either solver's values are viewed.
- Collection cap 600 seconds; exact labeling cap 600 seconds. No external Macondo data or retired experiment positions are inputs.

## Safe program representation

Programs are immutable expression trees over fixed normalized terminals:

move_score, score_diff_after_move, leave_value, leave_tile_points, leave_count, vowel_consonant_imbalance, board_occupancy, opened_triple_word_count, opponent_rack_points, the existing static equity output, and constant 1.

Operators: addition, subtraction, multiplication, protected division, minimum, maximum, absolute value, and negation. Protected division returns its numerator when the denominator magnitude is below 1e-9. Clamp intermediate magnitudes to 1e6; non-finite output or a tree over 31 nodes/depth 6 is invalid and receives worst development fitness. No Python eval, external code generation, or model API is used.

## Treatment and control

- **Treatment:** MAP-Elites archive with behavior descriptors computed on development actions: prediction correlation with immediate move score in three bins (negative, neutral, positive) × prediction correlation with leave value in three bins. One elite per descriptor cell, ranked by lower mean exact regret; complexity breaks ties. Parent selection samples occupied cells uniformly, retaining stepping stones across scoring styles.
- **Control:** single-objective genetic programming with the same initial population, grammar, mutation/crossover operators, program-evaluation budget, and development examples; retain only the lowest-regret individual.
- Both arms evaluate **2,048 unique candidate programs** each. Their first 64 initial programs are identical (master seed 6695000); subsequent arm streams use fixed seeds 6695001 (QD) and 6695002 (single-objective). Each candidate receives the same complete development position/action set. No early stopping based on held-out results.
- Operators and probabilities: subtree mutation 0.70, subtree crossover 0.20, terminal/operator structural mutation 0.10. Initialization and operator implementation are frozen before collection labels are opened.
- Each candidate selects the action with maximum predicted terminal score difference. Baseline chooses the maximum existing static equity output computed by the frozen feature extractor.

## Metrics and advancement criteria

Primary held-out metric: per-game mean exact root-action regret (exact best action value minus selected action value), averaged equally over games. Compare QD archive winner and single-objective winner separately against static equity. Bootstrap whole game groups, 10,000 resamples, NumPy PCG64 seed 6695001.

Candidate advancement for a later strategic diagnostic requires all of:

1. integrity, legality, tile conservation, and all ten independent oracle checks pass;
2. at least 25 held-out game groups;
3. QD reduces mean exact regret versus static equity by at least **2.0 points** and the paired game-cluster 95% bootstrap interval for the improvement has lower endpoint **> 0**;
4. QD is not worse than the single-objective control by more than 1.0 point on the held-out point estimate; and
5. at least 4 of 9 QD behavior cells are occupied, with the cell-level archive preserved.

The evolutionary mechanism is a failure for the registered task if the archive produces no held-out improvement, if only development improves, or if the result depends on a single behavior cell. Results remain diagnostic even if every gate passes; exact-endgame action regret is not Macondo match strength.

## Compute and reproducibility

Hard cap: 1,800 seconds total after label freeze. Record exact programs, parent IDs, operators, archive cell, behavior descriptors, development fitness, and held-out result for every retained elite; archive all cells including inferior stepping stones. No repeated evolution run or parameter change after held-out scoring.

Freeze collector, labeler, independent oracle, feature extractor, GP/QD implementation, Python/Rust versions, lexicon, and cohort hashes before scoring. Record runtime by stage and peak memory. Release the held-out file to the analyzer only after candidate program hashes and the selected development winners are frozen.

## Correctness, falsification, and interpretation

- Any mismatch in legal-action identity, transition, tile conservation, exact label, or oracle parity invalidates value comparisons.
- If games fail the minimum state floor, classify as cohort infeasibility, not evaluator failure.
- If static equity and exact best actions agree on nearly all held-out roots, there is insufficient diagnostic headroom; do not broaden the cohort after seeing labels.
- If QD has lower development regret but not held-out regret, classify as overfit/generalization failure. Preserve the evolved programs and occupied/empty cells.
- Passing supports only the claim that this symbolic search family found a useful offline action-value approximation in the sampled restricted endgame distribution.

## External transfer and licensing

FunSearch demonstrated evolutionary search over programs with fitness evaluation and diversity-preserving islands; MAP-Elites stores high-quality elites across behavior descriptors. Their original tasks and compute setups differ from Scrabble and do not imply this treatment will help. This experiment replaces LLM proposal generation with deterministic local mutation/crossover because execution is single-agent and no external model inference is permitted. Only the general published algorithmic ideas are transferred; no code is copied. References and precise transfer notes are in M-668_post_disposition_three_family_slate.md.
