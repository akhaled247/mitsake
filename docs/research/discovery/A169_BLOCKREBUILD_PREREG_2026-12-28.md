# A169 block and rebuild: preregistration

**Tree node:** A169 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A169 outcomes.

## Mechanism (frozen)

Block-and-rebuild selector on 60 fresh roots `9910200001-9910200240` (first60
valid; static prefix plies 3,5,7,9,11,13; bag>=20, >=2 guard-feasible support
actions). For each guard-feasible top-six support action and each of 12
coherent selection worlds `9910300001+root*12+w`, apply action, deterministic
refill, measure rival next-turn max score (`native_max_play_score`), apply
opponent max-score reply, then measure actor next-turn max score. Select action
maximizing `static_equity + 0.15 * mean(actor_next - rival_access)`. Controls
static-equity top and native champion seeds `9910500001-9910500060`;
evaluation worlds 16/root `9910400001+root*16+w` under static continuation.
Gate: candidate mean rival access < static control (lower rival access);
candidate mean net follow-up (actor_next - rival_access) > static control;
candidate eval spread > native with paired root-cluster bootstrap 95% CI
lower>0 (seed `9910600001`). Report rival access, net follow-up, spread/MP,
switches, timing; if gates pass add default-off
`SearchAgent(a169_block_rebuild=True)` parity/clock tests; else close.
Selection lineage seeds `9910300001-9910300720`.

Seed bands exact-boundary checked before prereg: roots
`9910200001-9910200240`; selection `9910300001-9910300720`; eval
`9910400001-9910400960`; native `9910500001-9910500060`; bootstrap
`9910600001`.
