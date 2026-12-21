# M1172: board-scored expected next-turn bingo value

Status: prospectively registered after M1171's runner integrity stop; no M1171 results enter the cohort or threshold selection.

## Question and hypothesis

Test whether choosing among legal root plays by `move score + expected actual board-scored bingo points after refill` improves held-out one-refill bingo utility over `move score + KLV2(current leave)`. Normal legal move generation supplies exact board/premium bingo scores and includes 7- and 8-letter plays. This is distinct from a fixed +50 availability bonus and from static post-refill KLV2.

The motivation is Heuri's documented probability-weighted bingo-reward evaluator with board-conditioned legal bingo patterns. This reimplementation uses deterministic common-world sampling rather than copying source or adopting its fixed reward approximation. Source: González Romero et al., *A novel computer Scrabble engine based on state-of-the-art heuristics*, chapter 7, https://upcommons.upc.edu/bitstream/handle/2117/367333/TAGR1de1.pdf?sequence=1.

## Cohort and information boundary

Use M1126 `depth2` public traces, clusters 25–36, game 0. Freeze one legal Mitsake play view per cluster: clusters 25–30 use the earliest early view (bag>=45), and clusters 31–36 the earliest middle view (20<=bag<45). Selection uses only public decision-start fields, legal recorded action, phase and trace order. Freeze all roots, recorded action and public view before world generation. Use the six highest score-plus-KLV2 roots, or all available roots if fewer; require at least two legal alternatives in every view. No outcomes, hidden racks or later actions may enter selection.

For each frozen view derive 96 deterministic world IDs from the M1172 registration ID and public view hash. Each world uniformly samples the hidden opponent rack from public unseen tiles, shuffles the remaining bag, and is shared by all roots. Worlds 0–31 are discovery; worlds 32–95 are held out. No official match seeds or games are invoked.

## Fixed policy and held-out utility

Baseline root maximizes `move score + KLV2(current leave)` over the frozen root set. Candidate root maximizes discovery-world mean of `move score + maximum score of a legal seven-tile play after refill` over that same root set. If there is no legal bingo, bingo score is zero. Ties favor the baseline root, then original root order. Freeze the selected actions before holdout evaluation.

For each held-out world, refill each root's leave from the sampled remaining bag and use normal legal generation on that root's post-play board. The paired per-view utility delta is the candidate minus baseline in `root score + realized best legal bingo score`, using common worlds. Report root changes, phases, 10,000-replicate hierarchical percentile interval (resample 12 clusters, then 64 worlds within each view; RNG seed 1172), legality, seven-tile rack and tile-conservation checks, raw per-world root values and runtime.

## Advance gates

Advance only to an opt-in implementation proposal if all hold: at least 3/12 roots change and at least one in each phase; held-out mean gain >=+1.0 point/view and 95% interval lower bound >0; neither phase mean below -1.0; and all transitions pass legality and 100-tile conservation. Otherwise close without engine change or threshold retuning. These archived-position results are development evidence only; any strength claim requires fresh positions and a separate serious-opponent match.

## Integrity and limitations

M1171 stopped before a cohort summary after two views because one position had four roots and the runner incorrectly required six. M1172 fixes the root-count contract in a new runner, uses disjoint clusters, and requires at least two roots at preflight. The earlier partial M1171 rows are excluded. This screen omits opponent response and all non-bingo next-turn scores; it is not a win-rate estimate or production latency measure.
