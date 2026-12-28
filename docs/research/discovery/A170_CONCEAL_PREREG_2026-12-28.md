# A170 rack concealment setup: preregistration

**Tree node:** A170 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A170 outcomes.

## Mechanism (frozen)

Concealment selector on 60 fresh roots `9920200001-9920200240` (first60 valid;
static prefix plies 3,5,7,9,11,13; bag>=20, >=2 guard-feasible support
actions). For each guard-feasible top-six support action and each of 12
coherent selection worlds `9920300001+root*12+w`, apply action, refill, then
measure actor next-turn max score under: (a) opponent max-score reply and (b)
each of top-3 opponent equity-ranked legal replies. Simulated accurate block
loss = `max(0, baseline_next_score - min_next_score_over_top3_replies)`.
Select action maximizing `static_equity - 0.1 * mean(block_loss)`. Controls
static-equity top and native champion seeds `9920500001-9920500060`;
evaluation worlds 16/root `9920400001+root*16+w` under static continuation.
Gate: candidate mean accurate-block loss < static control; candidate eval
spread minus native champion has paired root-cluster bootstrap 95% CI
lower>0 (seed `9920600001`). Report block loss, spread/MP, switches, timing; if
gates pass add default-off `SearchAgent(a170_rack_concealment=True)`
parity/clock tests; else close. Selection lineage seeds
`9920300001-9920300720`.

Seed bands exact-boundary checked before prereg: roots
`9920200001-9920200240`; selection `9920300001-9920300720`; eval
`9920400001-9920400960`; native `9920500001-9920500060`; bootstrap
`9920600001`.
