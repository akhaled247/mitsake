# A151 playable exchange frontier: preregistration

**Tree node:** A151 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A151 outcomes.

## Mechanism (frozen)

On 60 fresh roots `9730200001-9730200240` (first60 valid; static prefix plies
3,5,7,9,11,13; bag>=20, >=2 guard-feasible support actions), compare all
guard-feasible frozen top-six support actions plus one deterministic legal
exchange candidate (`generate_exchanges(view.rack, bag)[0]` when bag>=7) by
mean terminal spread over 12 common coherent selection worlds under static-
equity continuation (`9730300001+root*12+w`). Candidate selects exchange only
if its selection-world spread strictly exceeds the best support action;
otherwise selects best support action. Controls: static-equity support top
and native champion seeds `9730500001-9730500060`. Evaluation worlds 16/root
`9730400001+root*16+w`. Gate: on switched roots, candidate eval spread minus
static-control eval spread has paired root-cluster bootstrap 95% CI lower>0
(seed `9730600001`); all-root candidate MP minus native MP is nonnegative.
Report switched roots, margins, spread/MP, timing; if gates pass add
default-off `SearchAgent(a151_exchange_frontier=True)` parity/clock tests;
else close.

Seed bands exact-boundary checked before prereg: roots
`9730200001-9730200240`; selection `9730300001-9730300720`; eval
`9730400001-9730400960`; native `9730500001-9730500060`; bootstrap
`9730600001`.
