# A155 fishing versus exchange: preregistration

**Tree node:** A155 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A155 outcomes.

## Mechanism (frozen)

On 60 fresh roots `9770200001-9770200240` (first60 valid; static prefix plies
3,5,7,9,11,13; bag>=20, >=2 guard-feasible support actions), form candidate
options = all guard-feasible top-six support actions plus, for each such action
with exactly one placement, the legal exchange of that single physical tile
(keeping the other six rack tiles) when bag>=7. Select option by mean terminal
spread over 12 common coherent selection worlds `9770300001+root*12+w` under
static continuation; controls static-equity top and native champion seeds
`9770500001-9770500060`. Evaluation worlds 16/root
`9770400001+root*16+w`. A root is a fishing root if it had a one-tile support
option and legal single-tile exchange. Gate: on fishing roots candidate eval
spread minus static-control spread has paired root-cluster bootstrap 95% CI
lower>0 (seed `9770600001`); all-root candidate eval spread > native with
paired CI lower>0. Report fishing roots, spread/MP, switches, timing; if gates
pass add default-off `SearchAgent(a155_fishing_exchange=True)` parity/clock
tests; else close.

Seed bands exact-boundary checked before prereg: roots
`9770200001-9770200240`; selection `9770300001-9770300720`; eval
`9770400001-9770400960`; native `9770500001-9770500060`; bootstrap
`9770600001`.
