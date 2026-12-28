# A167 crossword scaffold: preregistration

**Tree node:** A167 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A167 outcomes.

## Mechanism (frozen)

Crossword scaffold selector on 60 fresh roots `9890200001-9890200240` (first60
valid; static prefix plies 3,5,7,9,11,13; bag>=20, >=2 guard-feasible support
actions). For each guard-feasible top-six support action, count empty cells
orthogonally adjacent to at least one occupied tile horizontally and at least
one occupied tile vertically after the action (single-tile multiword sockets);
select action maximizing `static_equity + 10 * sockets`. Controls static-equity
top and native champion seeds `9890500001-9890500060`; evaluation worlds
16/root `9890400001+root*16+w` under static continuation. Realized multiword
surplus on each eval world = next-turn actor best play score after candidate
refill and opponent max-score reply if the best play forms >1 word, else 0.
Gate: candidate mean realized multiword surplus > static control; candidate
eval MP > native champion with paired root-cluster bootstrap 95% CI lower>0
(seed `9890600001`). Report surplus, spread/MP, switches, timing; if gates pass
add default-off `SearchAgent(a167_crossword_scaffold=True)` parity/clock tests;
else close. Selection lineage seeds `9890300001-9890300720`.

Seed bands exact-boundary checked before prereg: roots
`9890200001-9890200240`; selection `9890300001-9890300720`; eval
`9890400001-9890400960`; native `9890500001-9890500060`; bootstrap
`9890600001`.
