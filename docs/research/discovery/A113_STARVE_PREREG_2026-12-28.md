# A113 vowel-starvation cost: preregistration

**Tree node:** A113 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A113 outcomes.

## Mechanism (frozen)

Predict turns to a future vowel-starved own turn (rack relative to actor,
excluding blank, containing zero vowels): fresh 300 static-equity games
`9290000001-9290000300`; own-turn states history>=2, bag>=8 record 13
public/own-rack features and target `min d in {1,2,3} with future own-turn
rack vowel_count == 0`, censored4; rows require 3 future turns. Ridge
(alpha=10, no intercept) freezes predictor; at roots action value averages
over 12 common coherent public worlds after candidate/refill/max-score reply:
`static_equity(action) - 3.0 * predicted_vowel_starvation_turns`; select
guard-feasible frozen top-six action. Frozen control selects static-equity
top; native champion compared.

## Holdout screen

60 fresh roots `9290200001-9290200240` (first60 valid; static prefix plies
3,5,7,9,11,13; bag>=20, >=2 guard-feasible support actions), native seeds
`9290500001-9290500060`; selection 12 worlds/root `9290300001+root*12+w`,
evaluation 16 worlds/root `9290400001+root*16+w` under static continuation.
Gate: candidate eval spread > native and static control in mean with paired
root-cluster bootstrap 95% CI lower>0 for candidate-minus-native; and
candidate mean future vowel-starved actor turns over next two static plays
not greater than control. Report spread/MP, starved counts, switches,
predictor train MAE, timing. If gates pass add default-off
`SearchAgent(a113_vowel_starvation=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`9290000001-9290000300`; roots `9290200001-9290200240`; selection
`9290300001-9290300720`; eval `9290400001-9290400960`; native
`9290500001-9290500060`; bootstrap `9290600001`.
