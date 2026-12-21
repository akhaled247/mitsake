# M1173: draw-aware exchange screen with authoritative tile order

Status: registered before corrected utility evaluation. This is a frozen-position proxy diagnostic, not a game-strength test.

## Question and correction

Does the M1128 exchange candidate pass its original decision-quality gates when exchange replacements follow Mitsake's actual game transition? M1128 added returned tiles to the pool before drawing replacements. `Game._exchange` instead draws from the old bag first, then returns and shuffles the exchanged tiles. M1128's exchange utilities are therefore rule-invalid and are not evidence for or against the candidate. M1173 corrects this transition only.

## Cohort and information boundary

Use exactly the 12 public views and recorded legal plays frozen by M1128, four each in the early (bag >=45), middle (20-44), and late (7-19) strata, from 12 distinct M1126 depth-2 clusters. Verify every view/action hash against `M1128_frozen_fixtures.json` before evaluation and preserve a separate M1173 fixture artifact. Do not change cohort selection based on M1128 outcomes. Sample hidden opponent racks from each public unseen multiset without replacement. Use deterministic M1173 world IDs derived from the preregistration ID, frozen view hash, and world index: 16 discovery and 32 held-out worlds per view. No official match seeds.

## Actions and utility

Baseline is the M1128-frozen recorded legal play. Exchange candidates are counts 1..7; for each count, choose the subset maximizing current KLV leave, with the same deterministic lexical tie break as M1128. On an exchange, remove those tiles from our rack, draw replacements from the bag after removing the sampled opponent rack, and only then return exchanged tiles to the bag. Simulate the opponent maximum-score legal reply and refill, then our maximum-score counter-play. Utility remains root score minus opponent reply score plus our counter-play score plus KLV leave after that counter-play. All alternatives share hidden-rack and downstream random streams. Record legality, inventory conservation, timing, and raw world values.

Select exchange count on the 16 discovery worlds, with ties favoring the baseline and then fewer exchanged tiles. Compare the selected fixed action to baseline on the 32 held-out worlds. Do not use M1128 results to select or alter actions, worlds, or gates.

## Advance gates

Keep the M1128 preregistered gates unchanged: exchange selected in at least 3/12 views; held-out average paired utility delta >= +2.0 points; two-level bootstrap 95% percentile interval (resample views, then held-out worlds within view; 10,000 replicates, seed 1128) lower bound >0; selected exchanges represented in all three strata; and no stratum mean below -2.0. All gates must pass to advance to an opt-in implementation. A pass remains a proxy signal only and requires later fresh-seed strength testing under existing rules.

## Provenance

Preserve this preregistration, the exact M1128 fixture identity check, runner, M1173 fixtures, raw per-world scores, aggregate, and closeout in the experiment directory. The fixed position cohort is reused because the prior screen's exchange transition was invalid; M1173's diagnostic worlds are fresh and independently keyed. No matches, champion changes, or strength claims are authorized by this screen.
