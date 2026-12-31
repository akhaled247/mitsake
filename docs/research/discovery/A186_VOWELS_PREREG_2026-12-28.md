# A186 vowel substitution classes: preregistration

**Tree node:** A186 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A186 outcomes.

## Mechanism (frozen)

Vowel substitution classes conditional on retained consonant structure. On 300
fresh static-equity training games `1170000001-1170000300`, record post-reply
actor states (history>=2, bag>=8) with target actor next static move score.
Candidate features: constant, counts for each of 21 consonants, total vowel
count (A/E/I/O/U pooled as interchangeable roles), consonant total, and
interactions of total vowel count with consonant total, S count, and blank
count. Frozen control features: the 28 full per-letter/blank counts. Both
ridge alpha=10. Calibration on 120 fresh games `1170100001-1170100120` in the
same state filter: deterministic sampled pairwise ranking error on 8,192 index
pairs (RNG seed `1170000001`) against actual next-turn scores; gate candidate
ranking error lower than control.

Root selection on 60 fresh roots `1170200001-1170200240` (first60 valid; static
prefix plies 3,5,7,9,11,13; bag>=20; >=2 guard-feasible support actions):
guard-feasible top-six actions evaluated by `static_equity(action) + predicted
next-turn score` from candidate vowel-class model after candidate, refill and
opponent max-score reply over 12 coherent selection worlds
(`1170300001+root*12+w`). Controls static-equity top and native champion seeds
`1170500001-1170500060`; evaluation worlds 16/root `1170400001+root*16+w`
under static continuation. Gate: candidate ranking error lower than control;
candidate eval spread > native champion with paired root-cluster bootstrap 95%
CI lower>0 (seed `1170600001`). Report ranking error/MAE, spread/MP, switches,
timing; if gates pass add default-off
`SearchAgent(a186_vowel_classes=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: train
`1170000001-1170000300`; calib `1170100001-1170100120`; roots
`1170200001-1170200240`; selection `1170300001-1170300720`; eval
`1170400001-1170400960`; native `1170500001-1170500060`; bootstrap
`1170600001`.
