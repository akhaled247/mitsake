# A164 decoy opening: preregistration

**Tree node:** A164 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A164 outcomes.

## Mechanism (frozen)

Realized three-ply net selector on 60 fresh roots `9860200001-9860200240`
(first60 valid; static prefix plies 3,5,7,9,11,13; bag>=20, >=2 guard-feasible
support actions). For each guard-feasible top-six support action and each of 12
coherent selection worlds `9860300001+root*12+w`, apply the action, deterministic
refill, opponent max-score reply, then actor next-turn max-score play; score =
`own_move1 - opponent_reply + own_next_max`. Select action maximizing mean
three-ply net. Controls static-equity top and native champion seeds
`9860500001-9860500060`; evaluation worlds 16/root
`9860400001+root*16+w` with terminal static-continuation spread/MP and the same
three-ply net computation. Gate: candidate mean realized three-ply net >
static control; candidate eval MP > native with paired root-cluster bootstrap
95% CI lower>0 (seed `9860600001`). Report three-ply net, spread/MP, switches,
timing; if gates pass add default-off `SearchAgent(a164_decoy_opening=True)`
parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: roots
`9860200001-9860200240`; selection `9860300001-9860300720`; eval
`9860400001-9860400960`; native `9860500001-9860500060`; bootstrap
`9860600001`.
