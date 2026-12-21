# M1171: board-scored expected next-turn bingo value

Status: registered before M1171 fixture extraction and world evaluation. This is an archived-position development screen, not a game-strength test.

## Question and hypothesis

Does a fixed root policy that adds expected **actual board-scored bingo points** after refill select better early/midgame roots than `move score + KLV2(current leave)`? Each sampled rack is evaluated with normal legal move generation, so a bingo contributes its actual board/premium score and the generator naturally includes 7- and 8-letter plays. This differs from the prior fixed +50 bingo-indicator proxy and from evaluating only static post-refill KLV2.

The idea is motivated by Heuri's documented leave evaluator, which weights bingo probability by expected reward and conditions legal bingo patterns on the board; this screen uses deterministic common-world sampling instead of copying its source or using its fixed reward approximation. Primary paper/thesis source: González Romero et al., *A novel computer Scrabble engine based on state-of-the-art heuristics*, chapter 7, https://upcommons.upc.edu/bitstream/handle/2117/367333/TAGR1de1.pdf?sequence=1.

## Cohort and information boundary

Use M1126 `depth2` public traces, clusters 13–24, game 0. Freeze one legal Mitsake play view per cluster: clusters 13–18 use the earliest eligible early view (bag >=45), clusters 19–24 the earliest eligible middle view (20<=bag<45). Selection may inspect public decision-start fields, legal recorded action and trace order only. Freeze six legal roots ranked by existing score-plus-KLV2, inserting the recorded legal action if needed. Do not read terminal outcomes, hidden opponent racks, or later actions for selection.

For each view derive 96 deterministic world IDs from the registration ID and frozen public view hash. Each world uniformly samples a hidden opponent rack from public unseen tiles and shuffles the remaining bag. The same hidden rack and bag order are shared across every root. Discovery uses worlds 0–31; holdout uses worlds 32–95. No official match seed or game is invoked.

## Fixed policy and held-out utility

Baseline root: maximize `move score + KLV2(current leave)` over the frozen six roots.

Candidate root: maximize discovery-world mean of `move score + best legal bingo score after refill` over the same roots. If no legal bingo exists, its bingo score is zero. Ties favor the baseline root, then original root order. The selected candidate is fixed before holdout evaluation.

For each holdout world and each root, play the root on its board, refill its leave from the sampled remaining bag to seven tiles, generate all legal plays, and record the maximum score among plays using all seven rack tiles. Both selected roots are scored on identical worlds. The primary paired per-view utility delta is candidate minus baseline in `root score + realized best legal bingo score`. Report root changes, phase means, a 10,000-replicate hierarchical percentile interval (resample 12 clusters, then worlds within each view; RNG seed 1171), exact legal action and rack checks, tile conservation, and runtime.

## Advance gates

Advance only to an opt-in implementation proposal if all hold: (1) candidate changes at least 3/12 roots and at least one in each phase; (2) held-out mean paired gain is >=+1.0 point/view and the hierarchical 95% interval lower bound is >0; (3) neither phase mean is below -1.0; and (4) all sampled transitions conserve tiles and produce seven-tile racks. Otherwise close with no engine change and no retuning on these views. Even a pass is only development evidence; fresh positions and a separate serious-opponent comparison are required before any strength/adoption claim.

## Reproducibility and limits

Preserve frozen fixtures, world IDs, per-world root outcomes, progress, aggregate, and closeout. This proxy models one refill and immediate bingo value without the opponent's intervening board play or non-bingo next-turn scores. Runtime is offline diagnostic cost, not production turn cost.
