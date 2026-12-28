# A154 seven-tile reset: preregistration

**Tree node:** A154 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A154 outcomes.

## Mechanism (frozen)

On 60 fresh roots `9760200001-9760200240` (first60 valid; static prefix plies
3,5,7,9,11,13; bag>=20, >=2 guard-feasible support actions), compare
guard-feasible top-six support actions plus the full seven-tile reset exchange
(`generate_exchanges` move with exchange length 7) by mean terminal spread
over 12 common coherent selection worlds (`9760300001+root*12+w`). Candidate
chooses reset only if strictly better than best support; otherwise best
support. Controls static-equity top and native champion seeds
`9760500001-9760500060`; evaluation worlds 16/root
`9760400001+root*16+w`. Gate: on switched roots candidate eval spread minus
static-control spread has paired root-cluster bootstrap 95% CI lower>0 (seed
`9760600001`); all-root candidate MP minus native nonnegative. Report
switched roots, spread/MP, timing; if gates pass add default-off
`SearchAgent(a154_full_reset=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: roots
`9760200001-9760200240`; selection `9760300001-9760300720`; eval
`9760400001-9760400960`; native `9760500001-9760500060`; bootstrap
`9760600001`.
