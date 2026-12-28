# A166 setup abandonment option: preregistration

**Tree node:** A166 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A166 outcomes.

## Mechanism (frozen)

Setup abandonment selector on 60 fresh roots `9880200001-9880200240` (first60
valid; static prefix plies 3,5,7,9,11,13; bag>=20, >=2 guard-feasible support
actions). For each guard-feasible top-six support action and each of 12
coherent selection worlds `9880300001+root*12+w`, apply the action, refill,
opponent max-score reply, then actor next-turn max-score (`native_max_play_score`)
as the flexible-switch payoff. Define disrupted-plan regret =
`max(0, candidate_immediate_score - actor_next_turn_max_score)`; select action
maximizing `static_equity - 0.1 * mean(regret)`. Controls static-equity top and
native champion seeds `9880500001-9880500060`; evaluation worlds 16/root
`9880400001+root*16+w` under terminal static continuation. Gate: candidate mean
disrupted-plan regret < static control; candidate eval spread > native with
paired root-cluster bootstrap 95% CI lower>0 (seed `9880600001`). Report
regret, spread/MP, switches, timing; if gates pass add default-off
`SearchAgent(a166_abandonment_option=True)` parity/clock tests; else close.
Selection lineage seeds `9880300001-9880300720`.

Seed bands exact-boundary checked before prereg: roots
`9880200001-9880200240`; selection `9880300001-9880300720`; eval
`9880400001-9880400960`; native `9880500001-9880500060`; bootstrap
`9880600001`.
