# A156 board freeze exchange: preregistration

**Tree node:** A156 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A156 outcomes.

## Mechanism (frozen)

On 60 fresh roots `9780200001-9780200240` (first60 valid; static prefix plies
3,5,7,9,11,13; bag>=20, >=2 guard-feasible support actions), when actor is
ahead (`margin>0`), board tile count >=30, bag>=7, and a full 7-tile exchange
is legal, candidate plays that full reset exchange (freezing board, no new
anchors); otherwise selects static-equity top among guard-feasible support
actions. Controls static-equity top and native champion seeds
`9780500001-9780500060`; evaluation worlds 16/root
`9780400001+root*16+w`. For each selected action compute mean immediate
opponent max-score reply points and terminal static-continuation spread/MP.
Gate: candidate mean reply score lower than static control; candidate eval MP
> native champion. Report reply scores, spread/MP, switched roots, timing; if
gates pass add default-off `SearchAgent(a156_board_freeze=True)` parity/clock
tests; else close.

Seed bands exact-boundary checked before prereg: roots
`9780200001-9780200240`; selection lineage `9780300001-9780300720`; eval
`9780400001-9780400960`; native `9780500001-9780500060`; bootstrap
`9780600001`.
