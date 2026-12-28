# A185 diminishing suffix inventory: preregistration

**Tree node:** A185 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A185 outcomes.

## Mechanism (frozen)

Competing inflection inventory penalty. Define suffix set `S,E,R,D,Y` for
common competing inflections. For each guard-feasible top-six support play,
count suffix letters in the remaining leave; candidate action value =
`static_equity(action) - 2.5 * max(0, suffix_count - 1)` (diminishing marginal
value for redundant suffixes competing for the same future stems). Frozen
static control uses exact `equity`; native uses champion seeds
`1160500001-1160500060`.

60 fresh roots `1160200001-1160200240` (first60 valid; static prefix plies
3,5,7,9,11,13; bag>=20; >=2 guard-feasible support actions); evaluation worlds
16/root `1160400001+root*16+w` under static continuation. Redundant-suffix root
= static control's selected leave contains at least 2 suffix letters (flag
defined before candidate evaluation). Gate: candidate mean eval spread on
redundant-suffix roots > static control on those roots; candidate overall eval
spread > static control with paired root-cluster bootstrap 95% CI lower>0
(seed `1160600001`). Report redundant-root count/outcomes, spread/MP, switches,
timing; if gates pass add default-off
`SearchAgent(a185_suffix_inventory=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: roots
`1160200001-1160200240`; eval `1160400001-1160400960`; native
`1160500001-1160500060`; bootstrap `1160600001`.
