# A165 anchor reservation: preregistration

**Tree node:** A165 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A165 outcomes.

## Mechanism (frozen)

Anchor reservation selector on 60 fresh roots `9870200001-9870200240`
(first60 valid; static prefix plies 3,5,7,9,11,13; bag>=20, >=2 guard-feasible
support actions). For each guard-feasible top-six support action, count empty
premium squares (non-center DL/TL/DW/TW) orthogonally adjacent to a board tile
after the action that were not covered by the action (reserved premium
entries); select action maximizing `static_equity + 5 * reserved_entries`.
Controls static-equity top and native champion seeds `9870500001-9870500060`;
evaluation worlds 16/root `9870400001+root*16+w` under static continuation. For each selected action on
eval worlds, after deterministic refill and opponent max-score reply, compute
actor next-turn max-score (`native_max_play_score`) as eventual anchor surplus;
also terminal static-continuation spread/MP. Gate: candidate mean eventual
anchor surplus > static control; candidate eval spread > native with paired
root-cluster bootstrap 95% CI lower>0 (seed `9870600001`). Report anchor
surplus, spread/MP, switches, timing; if gates pass add default-off
`SearchAgent(a165_anchor_reservation=True)` parity/clock tests; else close.
Selection lineage seeds `9870300001-9870300720`.

Seed bands exact-boundary checked before prereg: roots
`9870200001-9870200240`; selection `9870300001-9870300720`; eval
`9870400001-9870400960`; native `9870500001-9870500060`; bootstrap
`9870600001`.
